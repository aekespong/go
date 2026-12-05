#!/usr/bin/env bash
# Install the Bash integration into ~/.bashrc.
script_dir=$(builtin cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && builtin pwd)
exec python3 "$script_dir/src/python/install.py" bash "$@"
