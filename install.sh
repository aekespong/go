#!/usr/bin/env bash
# Install the Bash integration into ~/.bashrc.
script_dir=$(builtin cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && builtin pwd)
python3 "$script_dir/src/python/install.py" bash "$@"
install_status=$?
if [[ $install_status -eq 0 ]]; then
    printf '%s\n' 'To use go in this Bash session, run: source ~/.bashrc'
fi
exit "$install_status"
