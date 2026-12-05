# go – cd to directory shortcuts

`go` is a replacement for cd and changes the current directory to locations which has predefined shortcut names.

Usage: `go name`

`go --add` saves named directory shortcuts. 

It is available both for Bash on Linux or PowerShell on Windows. 
The same Python implementation powers both shells.

## Usage menu

```text
go                 Show shortcuts and select a number
go 1               Change to the first shortcut in alphabetical order
go project         Change to a named shortcut
go pro             Search by name or directory prefix
go '*roj'          Search for text anywhere (quote the * in the shell)
go --add           Add a shortcut interactively
go add .           Save the current directory under a name
go del project     Remove a shortcut (also: rem)
go recent [levels] List by most recently modified file and select a directory
go list            Alias for recent (also: --list)
go --bare          List recent shortcuts without selection
go clean           Confirm removal of shortcuts to missing directories
go --sort          Sort the configuration by shortcut name
go --edit          Edit the configuration (also: -e)
go project open    Open a shortcut in the system file manager
go . open          Open the current directory in the system file manager
gogrep project     Filter the shortcut list (alias: gog)
```

The interactive menu offers to clean missing shortcuts before selection. `recent` scans direct files by default; `go recent 2` also includes the next directory level. When several fuzzy matches exist, the command lists them and asks for a more specific name.

`gogrep` accepts a grep expression and options on Linux; on PowerShell it accepts one `Select-String` regular expression. Without arguments it lists all shortcuts. The root `gogrep.sh` and `gogrep.ps1` launchers also work directly.

## Installation

Follow [../INSTALL.md](install.md) for Bash and PowerShell installation, requirements, profile setup, configuration and troubleshooting.

## License

This project's source code is available under a custom [Repository Attribution License](LICENSE). It is free to use, modify and distribute, including commercially, provided you include a link to [github.com/aekespong/go](https://github.com/aekespong/go) in your documentation, README or credits. The repository link is the only required attribution; you do not have to publish your modifications. This is a custom license, not standard MIT.

## Layout and development

Feel free to contribute and send in PR:s

Root launchers load `src/bash/` or `src/win_ps/`. Both shells use the shared Python code in `src/python/go/`, started by `src/python/run.py`. 


Tests live in `tests/`. Run them with `uv run --with pytest pytest` or install pytest and run `python -m pytest`.

| File | Responsibility | Current functions |
| --- | --- | --- |
| `go.py` | Command entry point: read arguments and route each command to the right function. Keep the help text here too. | `main` |
| `go_func.py` | Core shortcut operations: add, remove, find and select shortcuts. | `add_mapping`, `remove_mapping`, `sort_mappings`, `find_matching_shortcuts`, `get_path`, `get_path_by_number` |
| `go_menu.py` | Menus, prompts and display formatting. | `interactive_menu`, `prompt_for_path`, `prompt_to_delete_missing_mappings`, `clean_missing_mappings`, `format_mapping_lines`, `format_recent_mapping_lines`, `print_paged_lines`, `list_recent_mappings`, `print_recent_mappings` |
| `go_config.py` | Read and write the shortcut configuration. | `CONFIG_FILE` (constant), `load_mappings`, `save_mappings`, `edit_config` |
| `go_system.py` | Lower-level interaction with files, directories, time and the shell. | `emit_path`, `latest_file_mtime`, `format_time_ago`, `list_browse_directories`, `open_directory` |

`__init__.py` remains a small package entry point alongside these five implementation files. `src/python/run.py` starts the application.
