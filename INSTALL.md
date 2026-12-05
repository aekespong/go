# Installation and setup

Install `go` by keeping this checkout in a permanent location and running the installer for your shell. Start with the basic steps below, then use the remaining sections for profile setup, configuration and troubleshooting.

## Requirements

- Python 3.13 or newer. On Windows, install Python with the `py` launcher or make `python` available on PATH.
- Linux: Bash and `python3`. Windows: PowerShell 5.1 or PowerShell 7.

## Install on Linux (Bash)

Keep this checkout in its installed location. From its root, run:

```bash
./install.sh
source ~/.bashrc
```

The installer creates `~/.bashrc` if needed and adds or updates a marked block that loads this checkout. Open a new Bash session instead of sourcing the profile if preferred. Run `go --add` to add a shortcut.

## Install on Windows (PowerShell)

Keep this checkout in its installed location. From its root in PowerShell, run:

```powershell
.\install.ps1
. $PROFILE
```

The installer uses the current PowerShell host's user profile (`$PROFILE`), creating the file and its parent directories if needed. Run the installer separately in PowerShell 5.1 and PowerShell 7 if you use both, because they can have different profiles. Open a new PowerShell session instead of reloading the profile if preferred. Run `go --add` to add a shortcut.

Both installers preserve existing profile content and update their marked block when run again, including after moving the checkout. An existing manual source of the same launcher is left in place. If the markers are damaged, the installer reports an error so they can be repaired manually. The installers do not change saved shortcuts.

If PowerShell blocks scripts, review its execution policy with `Get-ExecutionPolicy -List`; `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` permits local scripts for the current user, subject to organizational policy.

PowerShell also provides `wgo`, `wgogrep`, and `wgog` as aliases for `go`, `gogrep`, and `gog`. For example, use `wgo project` or `wgogrep project`; all arguments and the configuration are shared.

`go` is a shell function because a separate process cannot change its parent shell's directory. It takes precedence over another command named `go` in that shell; invoke the Go compiler explicitly by its executable path when needed.

## Configuration

Mappings are stored as UTF-8 JSON in `~/.config/go_mappings.json` on both systems (on Windows, `~` is your user profile). A new installation starts empty; the directory and file are created when the first shortcut is saved. Paths belong to the machine on which they were saved.

```json
{
  "project": "/home/user/work/project"
}
```

Windows paths in JSON need escaped backslashes, for example `"C:\\Users\\user\\work\\project"`. `go --edit` uses `VISUAL` or `EDITOR` if set, otherwise `micro` on Linux or Notepad on Windows. The editor must be available on PATH.

## Manual profile setup

As an alternative to the installers, add the appropriate line to your shell profile using the actual absolute path to this checkout.

Bash (`~/.bashrc`):

```bash
source "$HOME/projects/go/go_functions.sh"
```

PowerShell (`$PROFILE`):

```powershell
. "$HOME\projects\go\go_functions.ps1"
```

Create the profile and its parent directories if they do not exist. Reload the profile or open a new shell afterward. Dot-source the PowerShell launcher; running it as a separate script cannot change your current directory.

## Verify the installation

In either shell, run `go --add`, enter a shortcut name and an existing directory, then run `go name` with that name. On PowerShell, `wgo name` works too. Names may contain letters, numbers, underscores and hyphens; names made only of numbers and command names such as `recent` are reserved.

Use `go --bare` to list saved shortcuts without a prompt. See [QUICKREF](QUICKREF.md) for all commands.

## Troubleshooting and moving the checkout

- If the command is missing, reload the shell profile and check that its launcher path points to this checkout. PowerShell started with `-NoProfile` does not load it automatically.
- If Python cannot be found, check `python3 --version` on Linux or `py -3 --version` / `python --version` on Windows. The installers do not install Python.
- If you move the checkout, rerun the installer from its new location. Update any manually added source line yourself.
- If installation reports invalid or duplicate markers, inspect the profile and repair the `# >>> go directory shortcuts >>>` / `# <<< go directory shortcuts <<<` block before rerunning.
- If a shortcut points to a directory that was moved or deleted, recreate the shortcut or use `go clean` to remove it with confirmation.

## Remove profile integration

Remove the marked `go directory shortcuts` block, or the manually added source line, from the shell profile and open a new shell. Saved shortcuts remain in `~/.config/go_mappings.json`.
