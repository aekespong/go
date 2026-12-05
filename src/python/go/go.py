"""Command-line entry point for directory shortcuts."""

import sys

from .go_config import edit_config, load_mappings
from .go_func import add_mapping, get_path, get_path_by_number, remove_mapping, sort_mappings
from .go_menu import (clean_missing_mappings, interactive_menu, list_recent_mappings,
                      print_recent_mappings, prompt_to_delete_missing_mappings)
from .go_system import open_directory

help = """
cd - Change directory with predefined names
Usage:
    go add . | /add .   - Add the current directory and prompt for a shortcut name
    go --add            - Interactively add a new shortcut
    go del|rem <name>   - Remove a shortcut by name
    go --edit | -e      - Edit config file with your editor
    go                  - Interactive menu to select shortcut by number
    go <number>         - Output path for numbered shortcut (shell function will cd to it)
    go <shortname>      - Output path for shortname (shell function will cd to it)
    go <prefix>         - Fuzzy search: matches names/dirs starting with prefix
    go *<text>          - Fuzzy search: matches names/dirs containing text
    go <name> open      - Open a shortcut directory in the file manager
    go . open           - Open the current directory in the file manager
    go recent [levels]  - List shortcuts by recent files (default: 1 level)
    go --bare           - List recent shortcuts without a selection prompt
    go clean            - Remove shortcuts whose directories no longer exist
    go --sort           - Sort shortcut names in the JSON configuration file
"""


def main():
    # No arguments - show interactive menu
    if len(sys.argv) < 2:
        mappings = load_mappings()
        prompt_to_delete_missing_mappings(mappings)
        interactive_menu(mappings)
        return
    
    command = sys.argv[1]
    
    if command in ("--edit", "-e"):
        edit_config()
        return
    
    mappings = load_mappings()
    
    if len(sys.argv) == 3 and sys.argv[2] == "open":
        open_directory(mappings, command)
    elif command in ("list", "--list", "recent"):
        if len(sys.argv) > 3:
            print("Error: Usage: go recent [levels]", file=sys.stderr)
            sys.exit(1)
        try:
            max_depth = int(sys.argv[2]) if len(sys.argv) == 3 else 1
        except ValueError:
            print("Error: Recent levels must be a positive integer.", file=sys.stderr)
            sys.exit(1)
        if max_depth < 1:
            print("Error: Recent levels must be a positive integer.", file=sys.stderr)
            sys.exit(1)
        list_recent_mappings(mappings, max_depth=max_depth)
    elif command == "--bare":
        if len(sys.argv) != 2:
            print("Error: Usage: go --bare", file=sys.stderr)
            sys.exit(1)
        print_recent_mappings(mappings)
    elif command == "clean":
        clean_missing_mappings(mappings)
    elif command == "--sort":
        if len(sys.argv) != 2:
            print("Error: Usage: go --sort", file=sys.stderr)
            sys.exit(1)
        sort_mappings(mappings)
    elif command in ("add", "--add", "/add"):
        current_directory = "." if len(sys.argv) > 2 and sys.argv[2] == "." else None
        add_mapping(mappings, path=current_directory)
    elif command in ("del", "rem"):
        if len(sys.argv) < 3:
            print("Error: Usage: go del|rem <shortname>", file=sys.stderr)
            sys.exit(1)
        remove_mapping(mappings, sys.argv[2])
    else:
        # Try as number first, then as shortname
        if not get_path_by_number(mappings, command):
            get_path(mappings, command)


if __name__ == "__main__":
    main()
