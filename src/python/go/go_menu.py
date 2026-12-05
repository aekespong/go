"""Display shortcut lists and prompt for selections."""

import sys
from pathlib import Path

from .go_config import save_mappings
from .go_system import emit_path, format_time_ago, latest_file_mtime, list_browse_directories


def format_mapping_lines(mappings, numbered=False, now=None):
    """Format mappings as printable lines with updated times."""
    if not mappings:
        return ["No shortcuts configured."]

    sorted_items = sorted(mappings.items())
    max_len = max(len(k) for k, _ in sorted_items)

    # Calculate updated times
    updated_items = [
        (shortname, path, latest_file_mtime(path, max_depth=1))
        for shortname, path in sorted_items
    ]
    updated_values = [format_time_ago(mtime, now=now) for _, _, mtime in updated_items]
    updated_width = max(len(updated) for updated in updated_values)

    lines = ["Available shortcuts:"]
    if numbered:
        header = f"  {'#':<4} {'Name':<{max_len}}  {'Updated':<{updated_width}}  Path"
    else:
        header = f"  {'Name':<{max_len}}  {'Updated':<{updated_width}}  Path"
    lines.append(header)

    for idx, ((shortname, path, _mtime), updated) in enumerate(zip(updated_items, updated_values), 1):
        exists = "✓" if Path(path).exists() else "✗"
        if numbered:
            lines.append(f"  {idx:<4} {shortname:<{max_len}}  {updated:<{updated_width}}  {path}  {exists}")
        else:
            lines.append(f"  {shortname:<{max_len}}  {updated:<{updated_width}}  {path}  {exists}")

    return lines

def print_paged_lines(lines, file=sys.stdout):
    """Print lines with simple paging."""
    page_size = 25

    if len(lines) <= page_size or not file.isatty():
        print("\n".join(lines), file=file)
        return True

    for start in range(0, len(lines), page_size):
        print("\n".join(lines[start : start + page_size]), file=file)
        if start + page_size < len(lines):
            try:
                print("\nPress Enter to continue or q to quit...", end="", file=file, flush=True)
                resp = input()
                if resp.lower().startswith('q'):
                    print(file=file)
                    return False
            except (KeyboardInterrupt, EOFError):
                print(file=file)
                return False

    return True

def format_recent_mapping_lines(mappings, max_depth=1, now=None):
    """Format mappings ordered by the newest file below each mapped directory."""
    if not mappings:
        return ["No shortcuts configured."]

    recent_items = [
        (shortname, path, latest_file_mtime(path, max_depth=max_depth))
        for shortname, path in mappings.items()
    ]
    recent_items.sort(key=lambda item: (item[2] is not None, item[2] or 0), reverse=True)

    name_width = max(len(shortname) for shortname, _, _ in recent_items)
    updated_values = [format_time_ago(mtime, now=now) for _, _, mtime in recent_items]
    updated_width = max(len(updated) for updated in updated_values)
    lines = ["Recently modified files in:", f"  {'#':<4} {'Name':<{name_width}}  {'Updated':<{updated_width}}  Path"]
    for idx, ((shortname, path, mtime), updated) in enumerate(zip(recent_items, updated_values), 1):
        exists = "✓" if Path(path).exists() else "✗"
        lines.append(f"  {idx:<4} {shortname:<{name_width}}  {updated:<{updated_width}}  {path}  {exists}")

    return lines

def list_recent_mappings(mappings, max_depth=1):
    """List shortcuts ordered by their most recently modified file and allow selection."""
    lines = format_recent_mapping_lines(mappings, max_depth=max_depth)
    
    if len(lines) <= 1:
        print("\n".join(lines))
        return

    # Build sorted list matching the format_recent_mapping_lines order
    recent_items = [
        (shortname, path, latest_file_mtime(path, max_depth=max_depth))
        for shortname, path in mappings.items()
    ]
    recent_items.sort(key=lambda item: (item[2] is not None, item[2] or 0), reverse=True)

    print("\n".join(lines))
    print()

    try:
        choice = input(f"Enter number to cd (1-{len(recent_items)}) or q to quit: ").strip()
        if choice.lower() == 'q' or not choice:
            return

        idx = int(choice) - 1
        if idx < 0 or idx >= len(recent_items):
            print(f"Error: Invalid number. Please enter 1-{len(recent_items)}", file=sys.stderr)
            sys.exit(1)

        _shortname, path, _ = recent_items[idx]
        if not Path(path).exists():
            print(f"Error: Path does not exist: {path}", file=sys.stderr)
            sys.exit(1)

        emit_path(path)
    except ValueError:
        print("Error: Please enter a valid number", file=sys.stderr)
        sys.exit(1)
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.", file=sys.stderr)
        sys.exit(0)

def print_recent_mappings(mappings, max_depth=1):
    """Print recently modified shortcuts without prompting for a selection."""
    print("\n".join(format_recent_mapping_lines(mappings, max_depth=max_depth)))

def clean_missing_mappings(mappings):
    """Prompt to remove shortcuts whose mapped directories no longer exist."""
    missing_items = sorted(
        (shortname, path)
        for shortname, path in mappings.items()
        if not Path(path).exists()
    )
    if not missing_items:
        print("No missing shortcuts.")
        return

    name_width = max(len(shortname) for shortname, _ in missing_items)
    print("Missing shortcuts:")
    for shortname, path in missing_items:
        print(f"  {shortname:<{name_width}}  {path}")

    removed = False
    for shortname, path in missing_items:
        try:
            response = input(f"Remove {path} (Y/n)? ").strip().lower()
        except (KeyboardInterrupt, EOFError):
            print("\nCancelled.")
            break
        if response in ("", "y", "yes"):
            del mappings[shortname]
            removed = True
            print(f"✓ Removed: {shortname} → {path}")

    if removed:
        save_mappings(mappings)

def prompt_to_delete_missing_mappings(mappings):
    """Offer to remove missing shortcuts before showing the main menu."""
    missing_items = [
        (shortname, path)
        for shortname, path in mappings.items()
        if not Path(path).exists()
    ]
    if not missing_items:
        return

    try:
        sys.stderr.write("Delete non existent projects (Y/n)? ")
        sys.stderr.flush()
        response = input().strip().lower()
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.")
        return

    if response not in ("", "y", "yes"):
        return

    removed = False
    for shortname, path in missing_items:
        try:
            sys.stderr.write(f"Delete non-existent project with {path} (Y/n)? ")
            sys.stderr.flush()
            response = input().strip().lower()
        except (KeyboardInterrupt, EOFError):
            print("\nCancelled.")
            break

        if response in ("", "y", "yes"):
            del mappings[shortname]
            removed = True
            print(f"✓ Removed: {shortname} → {path}")

    if removed:
        save_mappings(mappings)

def prompt_for_path():
    """Prompt user to enter a path or select from browsed directories."""
    dirs = list_browse_directories()

    if dirs:
        print("\nAvailable directories:")
        for idx, d in enumerate(dirs, 1):
            print(f"  {idx}. {d}")
        print(f"\nEnter number (1-{len(dirs)}) or full path: ", end="")
    else:
        print("Enter full path: ", end="")

    choice = input().strip()

    if choice.isdigit():
        idx = int(choice) - 1
        if 0 <= idx < len(dirs):
            return str(dirs[idx])
        print(f"Error: Invalid number. Please enter 1-{len(dirs)}", file=sys.stderr)
        sys.exit(1)

    return choice

def interactive_menu(mappings):
    """Show interactive menu to select shortcut by number."""
    if not mappings:
        print("No shortcuts configured. Use 'go --add' to add one.", file=sys.stderr)
        return
    
    sorted_items = sorted(mappings.items())
    
    from .go import help

    print(help, file=sys.stderr)
    # Display numbered list to stderr so it shows even when stdout is captured.
    if not print_paged_lines(format_mapping_lines(mappings, numbered=True), file=sys.stderr):
        return
    print("", file=sys.stderr)
    
    try:
        # Read from stdin, write prompt to stderr
        sys.stderr.write("Enter number to cd (or q to quit): ")
        sys.stderr.flush()
        choice = input().strip()
        if choice.lower() == 'q':
            sys.exit(0)
        
        idx = int(choice) - 1
        if idx < 0 or idx >= len(sorted_items):
            print(f"Error: Invalid number. Please enter 1-{len(sorted_items)}", file=sys.stderr)
            sys.exit(1)
        
        shortname, path = sorted_items[idx]
        if not Path(path).exists():
            print(f"Error: Path does not exist: {path}", file=sys.stderr)
            sys.exit(1)
        
        emit_path(path)
    except ValueError:
        print("Error: Please enter a valid number", file=sys.stderr)
        sys.exit(1)
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.", file=sys.stderr)
        sys.exit(0)
