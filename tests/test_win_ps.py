import json
import os
from pathlib import Path
import subprocess

import pytest


@pytest.mark.skipif(os.name != "nt", reason="Windows PowerShell integration")
def test_windows_aliases_navigate_filter_and_preserve_environment(tmp_path):
    target = tmp_path / "Projekt å [test]"
    target.mkdir()
    config = tmp_path / ".config" / "go_mappings.json"
    config.parent.mkdir()
    config.write_text(json.dumps({"project": str(target)}), encoding="utf-8")
    wrapper = Path(__file__).resolve().parents[1] / "go_functions.ps1"
    command = """
$ErrorActionPreference = 'Stop'
. $env:GO_TEST_WRAPPER
$env:GO_PATH_FILE = 'sentinel'
wgo project | Out-Null
if ($LASTEXITCODE -ne 0 -or (Get-Location).Path -ne $env:GO_TEST_TARGET) { throw 'navigation' }
if ($env:GO_PATH_FILE -ne 'sentinel') { throw 'environment restoration' }
foreach ($name in @('wgogrep', 'wgog')) {
    $lines = @(& $name project)
    if ($lines.Count -ne 1 -or $lines[0] -notmatch 'project') { throw 'filtering' }
}
$ErrorActionPreference = 'Continue'
wgo nonexistent 2>$null
if ($LASTEXITCODE -ne 1 -or (Get-Location).Path -ne $env:GO_TEST_TARGET) { throw 'error status or location' }
exit 0
"""
    result = subprocess.run(
        ["powershell.exe", "-NoProfile", "-Command", command],
        env={**os.environ, "USERPROFILE": str(tmp_path),
             "GO_TEST_WRAPPER": str(wrapper), "GO_TEST_TARGET": str(target),
             "PYTHONIOENCODING": "utf-8"},
        capture_output=True, text=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
