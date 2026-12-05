"""Read, save and edit the shortcut configuration."""

import json
import os
import shlex
import shutil
import subprocess
import sys
from pathlib import Path

CONFIG_FILE = Path.home() / ".config/go_mappings.json"


def load_mappings():
    """Load mappings from config file, create with defaults if not exists."""
    if not CONFIG_FILE.exists():
        return {}

    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            mappings = json.load(f)
        # Expand tildes in all paths when loading
        return {k: str(Path(v).expanduser()) for k, v in mappings.items()}
    except json.JSONDecodeError:
        print(f"Error: Invalid JSON in {CONFIG_FILE}", file=sys.stderr)
        sys.exit(1)

def save_mappings(mappings):
    """Save mappings to config file."""
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(mappings, f, indent=2)

def edit_config():
    """Open config file in micro editor."""
    # Ensure config file exists
    if not CONFIG_FILE.exists():
        CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
        save_mappings(load_mappings())
    
    editor = os.environ.get("VISUAL") or os.environ.get("EDITOR")
    command = shlex.split(editor, posix=os.name != "nt") if editor else (["notepad"] if os.name == "nt" else ["micro"])
    if not shutil.which(command[0]):
        print(f"Error: Editor not found: {command[0]}. Set VISUAL or EDITOR.", file=sys.stderr)
        sys.exit(1)
    try:
        subprocess.run([*command, str(CONFIG_FILE)], check=True)
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"Error: Could not start editor: {error}", file=sys.stderr)
        sys.exit(1)

    try:
        response = input("Do you want to sort the list? (y/N): ").strip().lower()
    except (KeyboardInterrupt, EOFError):
        print()
        return

    if response in ("y", "yes"):
        from .go_func import sort_mappings

        sort_mappings(load_mappings())
