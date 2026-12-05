"""Create, remove, find and select shortcuts."""

import sys
import unicodedata
from pathlib import Path

from .go_config import CONFIG_FILE, save_mappings
from .go_menu import format_mapping_lines, print_paged_lines, prompt_for_path
from .go_system import emit_path


def sort_mappings(mappings):
    """Sort shortcut names alphabetically in the JSON configuration file."""
    save_mappings(dict(sorted(mappings.items())))
    print(f"✓ Sorted shortcuts in {CONFIG_FILE}")

def add_mapping(mappings, path=None):
    """Interactively add a new mapping, optionally using a supplied path."""
    print("Add new shortcut")
    print("-" * 40)

    shortname = input("Short name: ")
    if not shortname:
        print("Error: Shortname cannot be empty")
        sys.exit(1)

    if not all(
        char in "_-" or unicodedata.category(char)[0] in "LM" or char.isdecimal()
        for char in shortname
    ):
        print("Error: Shortname may contain letters, numbers, underscores and hyphens only.")
        sys.exit(1)
    if shortname.isdecimal():
        print("Error: Shortname cannot consist only of numbers; numbers select shortcuts.")
        sys.exit(1)
    if shortname in {"add", "--add", "/add", "del", "rem", "recent", "list", "--list",
                     "clean", "--bare", "--sort", "--edit", "-e"}:
        print("Error: Shortname is reserved for a go command.")
        sys.exit(1)

    if shortname in mappings:
        print(f"Warning: '{shortname}' already exists: {mappings[shortname]}")
        confirm = input("Overwrite? (y/n): ").strip().lower()
        if confirm != 'y':
            print("Cancelled.")
            sys.exit(0)

    if path is None:
        path = prompt_for_path()
    if not path:
        print("Error: Path cannot be empty")
        sys.exit(1)

    # Expand ~ and make absolute
    path = str(Path(path).expanduser().absolute())

    if not Path(path).exists():
        print(f"Warning: Path does not exist: {path}")
        confirm = input("Add anyway? (y/n): ").strip().lower()
        if confirm != 'y':
            print("Cancelled.")
            sys.exit(0)

    mappings[shortname] = path
    save_mappings(mappings)
    print(f"✓ Added: {shortname} → {path}")

def remove_mapping(mappings, shortname):
    """Remove a shortcut by name."""
    if shortname not in mappings:
        print(f"Error: Unknown shortcut '{shortname}'", file=sys.stderr)
        print("Use 'go recent' to see available shortcuts", file=sys.stderr)
        sys.exit(1)

    path = mappings[shortname]
    del mappings[shortname]
    save_mappings(mappings)
    print(f"✓ Removed: {shortname} → {path}")

def find_matching_shortcuts(mappings, query):
    """Find shortcuts matching a query by name or directory path.

    Search modes:
    - Default: prefix match on name or directory basename
    - '*query': contains match on name or directory basename

    Returns list of (shortname, path) tuples sorted by match quality.
    """
    contains_mode = query.startswith("*")
    search_term = query[1:] if contains_mode else query
    search_term = search_term.lower()

    if not search_term:
        return []

    prefix_matches = []
    contains_matches = []

    for shortname, path in mappings.items():
        name_lower = shortname.lower()
        basename_lower = Path(path).name.lower()

        if contains_mode:
            if search_term in name_lower or search_term in basename_lower:
                contains_matches.append((shortname, path))
        else:
            if name_lower.startswith(search_term) or basename_lower.startswith(search_term):
                prefix_matches.append((shortname, path))
            elif search_term in name_lower or search_term in basename_lower:
                contains_matches.append((shortname, path))

    return prefix_matches + contains_matches

def get_path_by_number(mappings, number):
    """Get path by number index (1-based)."""
    sorted_items = sorted(mappings.items())
    
    try:
        idx = int(number) - 1  # Convert to 0-based
        if idx < 0 or idx >= len(sorted_items):
            print(f"Error: Number {number} out of range (1-{len(sorted_items)})", file=sys.stderr)
            print_paged_lines(format_mapping_lines(mappings, numbered=True), file=sys.stderr)
            sys.exit(1)
        
        shortname, path = sorted_items[idx]
        if not Path(path).exists():
            print(f"Error: Path does not exist: {path}", file=sys.stderr)
            sys.exit(1)
        
        emit_path(path)
    except ValueError:
        return False
    return True

def get_path(mappings, shortname):
    """Get path for shortname (outputs path for shell function to change directory).

    Tries exact match first, then falls back to fuzzy search.
    """
    if shortname in mappings:
        path = mappings[shortname]
        if not Path(path).exists():
            print(f"Error: Path does not exist: {path}", file=sys.stderr)
            sys.exit(1)
        emit_path(path)
        return

    matches = find_matching_shortcuts(mappings, shortname)

    if len(matches) == 1:
        path = matches[0][1]
        if not Path(path).exists():
            print(f"Error: Path does not exist: {path}", file=sys.stderr)
            sys.exit(1)
        emit_path(path)
    elif len(matches) > 1:
        print(f"Multiple shortcuts match '{shortname}':", file=sys.stderr)
        for idx, (name, path) in enumerate(matches, 1):
            exists = "✓" if Path(path).exists() else "✗"
            print(f"  {idx}. {name}  →  {path}  {exists}", file=sys.stderr)
        print("Please use the full name or a more specific query.", file=sys.stderr)
        sys.exit(1)
    else:
        print(f"Can't find {shortname}", file=sys.stderr)
        sys.exit(1)
