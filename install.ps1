# Install the PowerShell integration into this host's current-user profile.
# After installation, run `. $PROFILE` in the current PowerShell session to
# load the go functions, or open a new PowerShell window.
$installer = Join-Path $PSScriptRoot 'src/python/install.py'
if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 $installer powershell --profile $PROFILE @args
} else {
    & python $installer powershell --profile $PROFILE @args
}
$installStatus = $LASTEXITCODE
if ($installStatus -eq 0) {
    Write-Host "To use go in this PowerShell session, run: . `$PROFILE"
}
exit $installStatus
