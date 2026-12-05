"""Filesystem, file manager and shell integration helpers."""

import os
import subprocess
import sys
import time
from pathlib import Path


def emit_path(path):
    """Return a selected path to the parent shell without capturing prompts."""
    destination = os.environ.get("GO_PATH_FILE")
    if destination:
        Path(destination).write_text(str(path), encoding="utf-8")
    else:
        print(path)

def latest_file_mtime(directory, max_depth=1):
    """Return the newest file modification time within a limited directory depth."""
    latest_mtime = None

    for root, directories, filenames in os.walk(directory, onerror=lambda _error: None):
        root_depth = len(Path(root).relative_to(directory).parts)
        for filename in filenames:
            file_path = Path(root) / filename
            if file_path.is_symlink():
                continue
            try:
                mtime = file_path.stat().st_mtime
            except OSError:
                continue
            if latest_mtime is None or mtime > latest_mtime:
                latest_mtime = mtime

        if root_depth >= max_depth - 1:
            directories[:] = []

    return latest_mtime

def format_time_ago(timestamp, now=None):
    """Format a timestamp as a compact relative time."""
    if timestamp is None:
        return "—"

    seconds = max(0, int((time.time() if now is None else now) - timestamp))
    intervals = (
        (365 * 24 * 60 * 60, "y"),
        (30 * 24 * 60 * 60, "mo"),
        (7 * 24 * 60 * 60, "w"),
        (24 * 60 * 60, "d"),
        (60 * 60, "h"),
        (60, "m"),
    )
    for interval, suffix in intervals:
        if seconds >= interval:
            return f"{seconds // interval}{suffix} ago"
    return "just now"

def list_browse_directories():
    """List top-level directories from ~/ ~/projects ~/clone for selection."""
    home = Path.home()
    search_dirs = [home, home / "projects", home / "clone"]
    dirs = []

    for search_dir in search_dirs:
        if not search_dir.is_dir():
            continue
        try:
            for entry in sorted(search_dir.iterdir()):
                if entry.is_dir() and not entry.name.startswith("."):
                    dirs.append(entry)
        except OSError:
            continue

    return dirs

def open_directory(mappings, directory):
    """Open a mapped directory, or the current directory, in the file manager."""
    if directory == ".":
        path = Path.cwd()
    else:
        if directory not in mappings:
            print(f"Error: Unknown shortcut '{directory}'", file=sys.stderr)
            print("Use 'go recent' to see available shortcuts", file=sys.stderr)
            sys.exit(1)
        path = Path(mappings[directory])

    if not path.is_dir():
        print(f"Error: Directory does not exist: {path}", file=sys.stderr)
        sys.exit(1)

    try:
        if os.name == "nt":
            os.startfile(str(path))
        else:
            subprocess.run(["open" if sys.platform == "darwin" else "xdg-open", str(path)], check=True)
    except (OSError, subprocess.CalledProcessError) as error:
        print(f"Error: Could not open file manager: {error}", file=sys.stderr)
        sys.exit(1)
