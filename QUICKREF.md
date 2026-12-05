# go – quick reference

See [../INSTALL.md](install.md) for installation and configuration.

```text
go                 Select a shortcut
go 1               Select by alphabetical number
go name            Select by name or prefix
go '*text'         Search for text anywhere
go --add           Add a shortcut
go add .           Add the current directory
go del name        Remove a shortcut (or rem)
go recent [levels] List by recent files and select (or list, --list)
go --bare          List without selecting
go clean           Remove missing shortcuts with confirmation
go --sort          Sort saved shortcuts
go --edit          Edit configuration (or -e)
go name open       Open a shortcut in the file manager
go . open          Open the current directory
gogrep pattern     Filter the list (or gog)
```

`gogrep` uses grep on Linux and `Select-String` on PowerShell.

PowerShell aliases: `wgo`, `wgogrep`, and `wgog` work like `go`, `gogrep`, and `gog`.
