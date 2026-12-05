$global:GoShortcutRunner = Join-Path (Split-Path $PSScriptRoot -Parent) 'python/run.py'

function global:go {
    $pathFile = [System.IO.Path]::GetTempFileName()
    $oldPathFile = $env:GO_PATH_FILE
    try {
        $env:GO_PATH_FILE = $pathFile
        if (Get-Command py -ErrorAction SilentlyContinue) {
            & py -3 $global:GoShortcutRunner @args
        } else {
            & python $global:GoShortcutRunner @args
        }
        $status = $LASTEXITCODE
        $destination = [System.IO.File]::ReadAllText($pathFile, [System.Text.Encoding]::UTF8)
        if ($status -eq 0 -and $destination) {
            Set-Location -LiteralPath $destination -ErrorAction Stop
            (Get-Location).Path
        }
        $global:LASTEXITCODE = $status
    } finally {
        $env:GO_PATH_FILE = $oldPathFile
        Remove-Item -LiteralPath $pathFile -ErrorAction SilentlyContinue
    }
}

function global:gogrep {
    if (Get-Command py -ErrorAction SilentlyContinue) {
        $lines = & py -3 $global:GoShortcutRunner --bare
    } else {
        $lines = & python $global:GoShortcutRunner --bare
    }
    if ($args.Count -eq 0) { $lines } else { $lines | Select-String -Pattern $args[0] | ForEach-Object { $_.Line } }
}
Set-Alias -Name gog -Value gogrep -Scope Global
Set-Alias -Name wgo -Value go -Scope Global
Set-Alias -Name wgogrep -Value gogrep -Scope Global
Set-Alias -Name wgog -Value gogrep -Scope Global
