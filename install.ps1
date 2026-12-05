# Install the PowerShell integration into this host's current-user profile.
$installer = Join-Path $PSScriptRoot 'src/python/install.py'
if (Get-Command py -ErrorAction SilentlyContinue) {
    & py -3 $installer powershell --profile $PROFILE @args
} else {
    & python $installer powershell --profile $PROFILE @args
}
exit $LASTEXITCODE
