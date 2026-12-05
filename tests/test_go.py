import os
from unittest.mock import patch

import pytest

import go.go as go
import go.go_func as go_func
import go.go_menu as go_menu
import go.go_config as go_config
import go.go_system as go_system


def test_sort_mappings_saves_alphabetical_shortcuts():
    mappings = {"zebra": "/z", "alpha": "/a", "middle": "/m"}

    with patch.object(go_func, "save_mappings") as save_mock:
        go_func.sort_mappings(mappings)

    assert list(save_mock.call_args.args[0]) == ["alpha", "middle", "zebra"]


def test_add_mapping_uses_supplied_current_directory_without_path_prompt(tmp_path):
    mappings = {}

    with (
        patch("builtins.input", return_value="project") as input_mock,
        patch.object(go_func, "save_mappings") as save_mock,
        patch("go.go_func.Path.absolute", return_value=tmp_path),
    ):
        go_func.add_mapping(mappings, path=".")

    assert mappings == {"project": str(tmp_path)}
    input_mock.assert_called_once_with("Short name: ")
    save_mock.assert_called_once_with(mappings)


def test_main_passes_current_directory_to_add_command():
    for command in ("add", "--add", "/add"):
        with (
            patch.object(go, "load_mappings", return_value={}),
            patch.object(go, "add_mapping") as add_mock,
            patch.object(go.sys, "argv", ["go.py", command, "."]),
        ):
            go.main()

        add_mock.assert_called_once_with({}, path=".")


def test_open_directory_opens_a_mapped_directory(tmp_path):
    directory = tmp_path / "project"
    directory.mkdir()

    with patch("go.go_system.subprocess.run") as run_mock, patch("go.go_system.os.startfile", create=True) as start_mock:
        go_system.open_directory({"project": str(directory)}, "project")

    if os.name == "nt":
        start_mock.assert_called_once_with(str(directory))
        run_mock.assert_not_called()
    else:
        run_mock.assert_called_once_with(["open" if go.sys.platform == "darwin" else "xdg-open", str(directory)], check=True)


def test_open_directory_opens_the_current_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    with patch("go.go_system.subprocess.run") as run_mock, patch("go.go_system.os.startfile", create=True) as start_mock:
        go_system.open_directory({}, ".")

    if os.name == "nt":
        start_mock.assert_called_once_with(str(tmp_path))
        run_mock.assert_not_called()
    else:
        run_mock.assert_called_once_with(["open" if go.sys.platform == "darwin" else "xdg-open", str(tmp_path)], check=True)


def test_main_runs_open_command_for_shortcuts_and_current_directory():
    for directory in ("project", "."):
        with (
            patch.object(go, "load_mappings", return_value={}),
            patch.object(go, "open_directory") as open_mock,
            patch.object(go.sys, "argv", ["go.py", directory, "open"]),
        ):
            go.main()

        open_mock.assert_called_once_with({}, directory)


def test_recent_mappings_sort_by_newest_file_and_show_time_ago(tmp_path):
    older = tmp_path / "older"
    newer = tmp_path / "newer"
    empty = tmp_path / "empty"
    older.mkdir()
    newer.mkdir()
    empty.mkdir()
    (older / "file.txt").touch()
    (newer / "file.txt").touch()
    now = 2_000_000_000
    os.utime(older / "file.txt", (now - 86_400, now - 86_400))
    os.utime(newer / "file.txt", (now - 3_600, now - 3_600))

    lines = go_menu.format_recent_mapping_lines(
        {"older": str(older), "newer": str(newer), "empty": str(empty)}, now=now
    )

    assert lines[1] == "  #    Name   Updated  Path"
    assert "1    newer  1h ago" in lines[2]
    assert "2    older  1d ago" in lines[3]
    assert "3    empty  —" in lines[4]


def test_recent_mappings_respect_requested_directory_level(tmp_path):
    directory = tmp_path / "project"
    child = directory / "child"
    directory.mkdir()
    child.mkdir()
    (directory / "direct.txt").touch()
    (child / "nested.txt").touch()
    now = 2_000_000_000
    os.utime(directory / "direct.txt", (now - 86_400, now - 86_400))
    os.utime(child / "nested.txt", (now - 60, now - 60))

    assert go_system.latest_file_mtime(directory, max_depth=1) == now - 86_400
    assert go_system.latest_file_mtime(directory, max_depth=2) == now - 60


def test_list_commands_use_recent_output():
    for command in ("recent", "list", "--list"):
        with (
            patch.object(go, "load_mappings", return_value={}),
            patch.object(go, "list_recent_mappings") as recent_mock,
            patch.object(go.sys, "argv", ["go.py", command]),
        ):
            go.main()

        recent_mock.assert_called_once_with({}, max_depth=1)


def test_main_passes_requested_recent_level():
    with (
        patch.object(go, "load_mappings", return_value={}),
        patch.object(go, "list_recent_mappings") as recent_mock,
        patch.object(go.sys, "argv", ["go.py", "recent", "2"]),
    ):
        go.main()

    recent_mock.assert_called_once_with({}, max_depth=2)


def test_main_rejects_an_invalid_recent_level(capsys):
    with (
        patch.object(go, "load_mappings", return_value={}),
        patch.object(go.sys, "argv", ["go.py", "recent", "0"]),
        pytest.raises(SystemExit) as error,
    ):
        go.main()

    assert "Recent levels must be a positive integer" in capsys.readouterr().err
    assert error.value.code == 1


def test_help_documents_new_commands():
    assert "go add . | /add ." in go.help
    assert "go recent [levels]" in go.help
    assert "go clean" in go.help
    assert "go <name> open" in go.help
    assert "go . open" in go.help
    assert "go list" not in go.help


def test_clean_missing_mappings_lists_and_removes_confirmed_entries(tmp_path, capsys):
    existing = tmp_path / "existing"
    existing.mkdir()
    missing_one = tmp_path / "missing-one"
    missing_two = tmp_path / "missing-two"
    mappings = {
        "keep": str(existing),
        "remove": str(missing_one),
        "skip": str(missing_two),
    }

    with (
        patch("builtins.input", side_effect=["", "n"]) as input_mock,
        patch.object(go_menu, "save_mappings") as save_mock,
    ):
        go_menu.clean_missing_mappings(mappings)

    output = capsys.readouterr().out
    assert "Missing shortcuts:" in output
    assert f"remove  {missing_one}" in output
    assert f"skip    {missing_two}" in output
    assert mappings == {"keep": str(existing), "skip": str(missing_two)}
    input_mock.assert_any_call(f"Remove {missing_one} (Y/n)? ")
    input_mock.assert_any_call(f"Remove {missing_two} (Y/n)? ")
    save_mock.assert_called_once_with(mappings)


def test_clean_missing_mappings_does_not_save_when_nothing_is_missing(tmp_path, capsys):
    mappings = {"existing": str(tmp_path)}

    with patch.object(go_menu, "save_mappings") as save_mock:
        go_menu.clean_missing_mappings(mappings)

    assert capsys.readouterr().out == "No missing shortcuts.\n"
    save_mock.assert_not_called()


def test_prompt_to_delete_missing_mappings_confirms_each_path(tmp_path, capsys):
    existing = tmp_path / "existing"
    existing.mkdir()
    missing_one = tmp_path / "missing-one"
    missing_two = tmp_path / "missing-two"
    mappings = {
        "keep": str(existing),
        "remove": str(missing_one),
        "skip": str(missing_two),
    }

    with (
        patch("builtins.input", side_effect=["", "", "n"]) as input_mock,
        patch.object(go_menu, "save_mappings") as save_mock,
    ):
        go_menu.prompt_to_delete_missing_mappings(mappings)

    assert mappings == {"keep": str(existing), "skip": str(missing_two)}
    assert input_mock.call_count == 3
    output = capsys.readouterr()
    assert "Delete non existent projects (Y/n)? " in output.err
    assert f"Delete non-existent project with {missing_one} (Y/n)? " in output.err
    assert f"Delete non-existent project with {missing_two} (Y/n)? " in output.err
    save_mock.assert_called_once_with(mappings)
    assert f"✓ Removed: remove → {missing_one}" in output.out


def test_main_checks_for_missing_mappings_before_showing_menu():
    with (
        patch.object(go, "load_mappings", return_value={}),
        patch.object(go, "prompt_to_delete_missing_mappings") as prompt_mock,
        patch.object(go, "interactive_menu") as menu_mock,
        patch.object(go.sys, "argv", ["go.py"]),
    ):
        go.main()

    prompt_mock.assert_called_once_with({})
    menu_mock.assert_called_once_with({})


def test_interactive_menu_does_not_prompt_after_quitting_paged_list():
    mappings = {"project": "/tmp/project"}

    with (
        patch.object(go_menu, "print_paged_lines", return_value=False),
        patch("builtins.input") as input_mock,
    ):
        go_menu.interactive_menu(mappings)

    input_mock.assert_not_called()


def test_main_runs_clean_command():
    with (
        patch.object(go, "load_mappings", return_value={}),
        patch.object(go, "clean_missing_mappings") as clean_mock,
        patch.object(go.sys, "argv", ["go.py", "clean"]),
    ):
        go.main()

    clean_mock.assert_called_once_with({})


def test_remove_mapping_deletes_shortcut(tmp_path, capsys):
    directory = tmp_path / "project"
    directory.mkdir()
    mappings = {"proj": str(directory)}

    with patch.object(go_func, "save_mappings") as save_mock:
        go_func.remove_mapping(mappings, "proj")

    assert mappings == {}
    save_mock.assert_called_once_with(mappings)
    assert "✓ Removed: proj" in capsys.readouterr().out


def test_remove_mapping_errors_on_unknown_shortcut(capsys):
    mappings = {"proj": "/some/path"}

    with pytest.raises(SystemExit) as error:
        go_func.remove_mapping(mappings, "unknown")

    assert error.value.code == 1
    assert "Unknown shortcut 'unknown'" in capsys.readouterr().err


def test_main_runs_del_command():
    with (
        patch.object(go, "load_mappings", return_value={}),
        patch.object(go, "remove_mapping") as rem_mock,
        patch.object(go.sys, "argv", ["go.py", "del", "proj"]),
    ):
        go.main()

    rem_mock.assert_called_once_with({}, "proj")


def test_main_runs_rem_command():
    with (
        patch.object(go, "load_mappings", return_value={}),
        patch.object(go, "remove_mapping") as rem_mock,
        patch.object(go.sys, "argv", ["go.py", "rem", "proj"]),
    ):
        go.main()

    rem_mock.assert_called_once_with({}, "proj")


def test_main_del_requires_shortname(capsys):
    with (
        patch.object(go, "load_mappings", return_value={}),
        patch.object(go.sys, "argv", ["go.py", "del"]),
        pytest.raises(SystemExit) as error,
    ):
        go.main()

    assert error.value.code == 1
    assert "Usage: go del|rem" in capsys.readouterr().err


def test_find_matching_shortcuts_prefix_by_name(tmp_path):
    proj = tmp_path / "project"
    proj.mkdir()
    clone = tmp_path / "clone"
    clone.mkdir()
    mappings = {"proj": str(proj), "clone": str(clone)}

    matches = go_func.find_matching_shortcuts(mappings, "cl")

    assert ("clone", str(clone)) in matches
    assert ("proj", str(proj)) not in matches


def test_find_matching_shortcuts_prefix_by_directory_name(tmp_path):
    mycode = tmp_path / "mycode"
    mycode.mkdir()
    mappings = {"mc": str(mycode)}

    matches = go_func.find_matching_shortcuts(mappings, "myc")

    assert ("mc", str(mycode)) in matches


def test_find_matching_shortcuts_contains_mode(tmp_path):
    proj = tmp_path / "project"
    proj.mkdir()
    data = tmp_path / "dataset"
    data.mkdir()
    mappings = {"proj": str(proj), "data": str(data)}

    matches = go_func.find_matching_shortcuts(mappings, "*ro")

    assert ("proj", str(proj)) in matches
    assert ("data", str(data)) not in matches


def test_find_matching_shortcuts_no_matches(tmp_path):
    mappings = {"proj": str(tmp_path)}

    matches = go_func.find_matching_shortcuts(mappings, "xyz")

    assert matches == []


def test_get_path_fuzzy_single_match(tmp_path):
    clone = tmp_path / "clone"
    clone.mkdir()
    mappings = {"cl": str(clone)}

    with patch("builtins.print") as print_mock:
        go_func.get_path(mappings, "cl")

    print_mock.assert_called_once_with(str(clone))


def test_get_path_fuzzy_multiple_matches_shows_menu(tmp_path, capsys):
    clone = tmp_path / "clone"
    clone.mkdir()
    cloud = tmp_path / "cloud"
    cloud.mkdir()
    mappings = {"clon": str(clone), "clou": str(cloud)}

    with pytest.raises(SystemExit) as error:
        go_func.get_path(mappings, "cl")

    assert error.value.code == 1
    output = capsys.readouterr().err
    assert "Multiple shortcuts match 'cl'" in output


def test_get_path_fuzzy_no_matches_shows_error(tmp_path, capsys):
    mappings = {"proj": str(tmp_path)}

    with pytest.raises(SystemExit) as error:
        go_func.get_path(mappings, "xyz")

    assert error.value.code == 1
    assert "Can't find xyz" in capsys.readouterr().err


def test_get_path_exact_match_takes_priority(tmp_path):
    proj = tmp_path / "project"
    proj.mkdir()
    mappings = {"proj": str(proj)}

    with patch("builtins.print") as print_mock:
        go_func.get_path(mappings, "proj")

    print_mock.assert_called_once_with(str(proj))


def test_list_browse_directories(tmp_path, monkeypatch):
    monkeypatch.setattr(go_system.Path, "home", lambda: tmp_path)
    (tmp_path / "projects").mkdir()
    (tmp_path / "clone").mkdir()
    (tmp_path / "projects" / "myproject").mkdir()
    (tmp_path / "clone" / "myclone").mkdir()
    (tmp_path / "documents").mkdir()
    (tmp_path / ".hidden").mkdir()

    dirs = go_system.list_browse_directories()

    dir_names = [d.name for d in dirs]
    assert "projects" in dir_names
    assert "clone" in dir_names
    assert "documents" in dir_names
    assert ".hidden" not in dir_names


def test_prompt_for_path_with_selection(tmp_path, monkeypatch):
    monkeypatch.setattr(go_system.Path, "home", lambda: tmp_path)
    (tmp_path / "projects").mkdir()
    (tmp_path / "myproject").mkdir()

    with patch("builtins.input", return_value="2"):
        result = go_menu.prompt_for_path()

    assert result == str(tmp_path / "projects")


def test_prompt_for_path_with_full_path():
    with patch("builtins.input", return_value="/some/path"):
        result = go_menu.prompt_for_path()

    assert result == "/some/path"


@pytest.mark.parametrize("flag", ["--edit", "-e"])
def test_edit_opens_existing_settings_even_with_invalid_json(flag, tmp_path, monkeypatch):
    config = tmp_path / "go_mappings.json"
    config.write_text("invalid JSON to repair")
    monkeypatch.delenv("VISUAL", raising=False)
    monkeypatch.setenv("EDITOR", "test-editor")
    with (patch.object(go_config, "CONFIG_FILE", config),
          patch.object(go.sys, "argv", ["go.py", flag]),
          patch.object(go_config.shutil, "which", return_value="test-editor"),
          patch.object(go_config.subprocess, "run") as run_mock,
          patch("builtins.input", return_value="n")):
        go.main()
    run_mock.assert_called_once_with(["test-editor", str(config)], check=True)
    assert config.read_text() == "invalid JSON to repair"


def test_edit_creates_missing_settings(tmp_path, monkeypatch):
    config = tmp_path / ".config" / "go_mappings.json"
    monkeypatch.delenv("VISUAL", raising=False)
    monkeypatch.setenv("EDITOR", "test-editor")
    with (patch.object(go_config, "CONFIG_FILE", config),
          patch.object(go_config.shutil, "which", return_value="test-editor"),
          patch.object(go_config.subprocess, "run"),
          patch("builtins.input", return_value="n")):
        go_config.edit_config()
    assert go_config.json.loads(config.read_text()) == {}


@pytest.mark.parametrize("flag", ["--edit", "-e"])
def test_shell_edit_keeps_output_attached_and_preserves_exit_status(flag):
    from pathlib import Path
    import subprocess

    if os.name == "nt":
        wrapper = Path(__file__).resolve().parents[1] / "go_functions.ps1"
        command = (
            ". '" + str(wrapper).replace("'", "''") + "'; "
            "function global:py { $global:LASTEXITCODE = 17 }; "
            "wgo " + flag + "; exit $LASTEXITCODE"
        )
        result = subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", command],
            capture_output=True, text=True,
        )
        assert result.returncode == 17
        assert result.stdout == ""
        assert result.stderr == ""
        return

    wrapper = Path(__file__).resolve().parents[1] / "go_functions.sh"
    result = subprocess.run(
        [
            "bash", "-c",
            'source "$1"; python3() { [[ "$BASH_SUBSHELL" == 0 ]] || exit 99; '
            'return 17; }; go "$2"',
            "bash", str(wrapper), flag,
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 17
    assert result.stdout == ""
    assert result.stderr == ""


@pytest.mark.parametrize("name", ["räksmörgås", "équipe-2", "项目_١", "a\u0308"])
def test_add_accepts_international_shortcut_names(name, tmp_path):
    mappings = {}
    with patch("builtins.input", return_value=name), patch.object(go_func, "save_mappings") as save:
        go_func.add_mapping(mappings, path=str(tmp_path))
    assert mappings == {name: str(tmp_path)}
    save.assert_called_once_with(mappings)


@pytest.mark.parametrize("name", ["foo bar", " foo", "foo ", "foo.bar", "foo/bar", "foo*", "123", "recent"])
def test_add_rejects_unusable_shortcut_names(name, tmp_path, capsys):
    mappings = {}
    with patch("builtins.input", return_value=name), patch.object(go_func, "save_mappings") as save:
        with pytest.raises(SystemExit) as exc:
            go_func.add_mapping(mappings, path=str(tmp_path))
    assert exc.value.code == 1
    assert "Error:" in capsys.readouterr().out
    assert mappings == {}
    save.assert_not_called()
