"""Install the shell integration in a user profile without replacing its contents."""

import argparse
import codecs
import os
from pathlib import Path
import shlex
import sys

BEGIN = "# >>> go directory shortcuts >>>"
END = "# <<< go directory shortcuts <<<"
ROOT = Path(__file__).resolve().parents[2]


def read_profile(path, shell):
    if not path.exists():
        return "", "utf-8-sig" if shell == "powershell" else "utf-8", "\r\n" if shell == "powershell" else "\n"
    data = path.read_bytes()
    if data.startswith((codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE)):
        encoding = "utf-16"
    elif data.startswith(codecs.BOM_UTF8):
        encoding = "utf-8-sig"
    else:
        encoding = "utf-8"
    content = data.decode(encoding)
    return content, encoding, "\r\n" if "\r\n" in content else "\n"


def already_installed(content, shell, launcher):
    """Recognize common manually installed forms for this same checkout."""
    for line in content.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if shell == "bash":
            try:
                words = shlex.split(line, comments=True)
            except ValueError:
                continue
            if len(words) != 2 or words[0] not in ("source", "."):
                continue
            value = os.path.expandvars(os.path.expanduser(words[1]))
        else:
            if not line.startswith(". "):
                continue
            value = line[2:].strip()
            if len(value) < 2 or value[0] not in "\"'" or value[-1] != value[0]:
                continue
            quote = value[0]
            value = value[1:-1]
            if quote == "'":
                value = value.replace("''", "'")
            else:
                value = value.replace("$HOME", str(Path.home())).replace("${HOME}", str(Path.home()))
        if os.path.normcase(os.path.abspath(value)) == os.path.normcase(os.path.abspath(launcher)):
            return True
    return False


def install(shell, profile, root=ROOT):
    launcher = root / ("go_functions.sh" if shell == "bash" else "go_functions.ps1")
    if not launcher.is_file():
        raise ValueError(f"Launcher not found: {launcher}")
    if '\n' in str(launcher) or '\r' in str(launcher):
        raise ValueError("The checkout path cannot contain a newline.")
    command = (f"source {shlex.quote(str(launcher))}" if shell == "bash"
               else ". '" + str(launcher).replace("'", "''") + "'")
    content, encoding, newline = read_profile(profile, shell)
    lines = content.splitlines(keepends=True)
    starts = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == BEGIN]
    ends = [i for i, line in enumerate(lines) if line.rstrip("\r\n") == END]
    if len(starts) != len(ends) or len(starts) > 1 or (starts and starts[0] >= ends[0]):
        raise ValueError(f"Invalid or duplicate go installation markers in {profile}; please repair them manually.")
    block = newline.join((BEGIN, command, END)) + newline
    if starts:
        updated = ''.join(lines[:starts[0]]) + block + ''.join(lines[ends[0] + 1:])
    elif already_installed(content, shell, launcher):
        return "already installed"
    else:
        separator = "" if not content or content.endswith(("\n", "\r")) else newline
        updated = content + separator + block
    if updated == content:
        return "already installed"
    profile.parent.mkdir(parents=True, exist_ok=True)
    profile.write_bytes(updated.encode(encoding))
    return "updated" if content else "created"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shell", choices=("bash", "powershell"))
    parser.add_argument("--profile", type=Path, help="Profile file to update")
    args = parser.parse_args()
    if args.shell == "powershell" and args.profile is None:
        parser.error("PowerShell must provide its $PROFILE via --profile")
    profile = args.profile or Path.home() / ".bashrc"
    try:
        result = install(args.shell, profile)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"Installation failed: {error}", file=sys.stderr)
        return 1
    print(f"{result.capitalize()}: {profile}")
    print("Reload with " + ("source ~/.bashrc" if args.shell == "bash" else ". $PROFILE") + " or open a new shell.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
