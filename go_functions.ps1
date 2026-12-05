# go: directory shortcuts for Windows PowerShell
#
# Installation (PowerShell 5.1 or PowerShell 7):
#   1. Keep this checkout in a permanent location and install Python 3.13+.
#      Make the Windows py launcher or python available on PATH.
#   2. From the checkout root, run `.\install.ps1`.
#   3. Reload with `. $PROFILE` or open a new PowerShell session, then run
#      `go --add` to create your first shortcut.
#   4. If execution policy blocks scripts, inspect `Get-ExecutionPolicy -List`.
#      Subject to organizational policy, local scripts can be enabled with
#      `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.
#
# How it works:
#   - This launcher uses $PSScriptRoot to find and dot-source
#     src/win_ps/functions.ps1 regardless of the current directory.
#   - That file defines global go and gogrep functions, plus gog, wgo,
#     wgogrep and wgog aliases. They call the shared src/python/run.py using
#     py -3 when available, otherwise python.
#   - Shortcuts are stored in ~/.config/go_mappings.json in the Windows user
#     profile; the file is created on first save. Windows paths are used here.
#   - For directory selection, Python writes a path to a temporary file named
#     by GO_PATH_FILE. The function reads and removes it, restores the prior
#     environment variable, and runs Set-Location in the current shell.
#   - gogrep filters the unprompted list with a Select-String expression.
#   - The go function can shadow another command named go. Use the Go
#     compiler's executable path when you need that command instead.
#
. (Join-Path $PSScriptRoot 'src/win_ps/functions.ps1')
