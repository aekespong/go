import codecs
from pathlib import Path

import pytest

from install import BEGIN, END, install


def test_bash_install_creates_and_updates_profile(tmp_path):
    root = tmp_path / "checkout with spaces"
    root.mkdir()
    (root / "go_functions.sh").touch()
    profile = tmp_path / "home" / ".bashrc"
    assert install("bash", profile, root) == "created"
    original = profile.read_bytes()
    assert not original.startswith(codecs.BOM_UTF8)
    assert b"source '" in original
    assert install("bash", profile, root) == "already installed"
    assert profile.read_bytes() == original
    new_root = tmp_path / "new checkout"
    new_root.mkdir()
    (new_root / "go_functions.sh").touch()
    assert install("bash", profile, new_root) == "updated"
    assert str(new_root) in profile.read_text()
    assert profile.read_text().count(BEGIN) == 1


def test_preserves_other_profile_content_and_manual_install(tmp_path, monkeypatch):
    root = tmp_path / "go"
    root.mkdir()
    (root / "go_functions.sh").touch()
    profile = tmp_path / ".bashrc"
    profile.write_text('export FOO=bar\nsource "$HOME/go/go_functions.sh"\n')
    monkeypatch.setenv("HOME", str(tmp_path))
    original = profile.read_bytes()
    assert install("bash", profile, root) == "already installed"
    assert profile.read_bytes() == original


def test_powershell_preserves_utf16_and_crlf(tmp_path):
    root = tmp_path / "it's go"
    root.mkdir()
    (root / "go_functions.ps1").touch()
    profile = tmp_path / "profile.ps1"
    original = "$x = 'å'\r\n"
    profile.write_bytes(original.encode("utf-16"))
    assert install("powershell", profile, root) == "updated"
    result = profile.read_bytes().decode("utf-16")
    assert result.startswith(original)
    assert "it''s go" in result
    assert "\r\n" in result
    assert install("powershell", profile, root) == "already installed"


def test_new_powershell_profile_has_utf8_bom(tmp_path):
    root = tmp_path / "checkout"
    root.mkdir()
    (root / "go_functions.ps1").touch()
    profile = tmp_path / "profile.ps1"
    assert install("powershell", profile, root) == "created"
    assert profile.read_bytes().startswith(codecs.BOM_UTF8)


def test_invalid_markers_do_not_modify_profile(tmp_path):
    root = tmp_path / "checkout"
    root.mkdir()
    (root / "go_functions.sh").touch()
    profile = tmp_path / ".bashrc"
    profile.write_text(f"before\n{BEGIN}\n")
    original = profile.read_bytes()
    with pytest.raises(ValueError, match="markers"):
        install("bash", profile, root)
    assert profile.read_bytes() == original
