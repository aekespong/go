# go: directory shortcuts for Bash
#
# Installation (Linux or Bash in WSL):
#   1. Keep this checkout in a permanent location and install Python 3.13+.
#   2. From the checkout root, run `./install.sh`.
#   3. Run `source ~/.bashrc` or open a new Bash session.
#   4. Run `go --add .` to create your first shortcut for the current directory.
#
# How it works:
#   - This launcher resolves its own directory, so the checkout can be moved
#     after rerunning the installer to update ~/.bashrc.
#   - It sources src/bash/functions.sh into the current shell. That file
#     defines the go and gogrep functions and the gog alias.
#   - The functions call src/python/run.py using python3. Shortcuts are kept
#     in ~/.config/go_mappings.json; the file is created when first saved.
#   - For directory selection, Python writes the chosen path to a temporary
#     file specified by GO_PATH_FILE. The Bash function reads and removes that
#     file, then runs cd in the current shell so the directory change persists.
#   - gogrep filters the unprompted shortcut list using grep.
#   - The go function shadows other commands named go in this shell. Use the
#     Go compiler's executable path when you need that command instead.
#
_go_root=$(builtin cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && builtin pwd)
source "$_go_root/src/bash/functions.sh"
unset _go_root
