#!/usr/bin/env bash
script_dir=$(builtin cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && builtin pwd)
if [[ $# -eq 0 ]]; then
    python3 "$script_dir/../python/run.py" --bare
else
    python3 "$script_dir/../python/run.py" --bare | grep "$@"
fi
