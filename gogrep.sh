#!/usr/bin/env bash
script_dir=$(builtin cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && builtin pwd)
exec "$script_dir/src/bash/gogrep.sh" "$@"
