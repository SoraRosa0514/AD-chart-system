param([switch]$Recreate)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

function Get-Python312 {
    $candidates = @()
    $pyLauncher = Get-Command py -ErrorAction SilentlyContinue
    if ($pyLauncher) {
        try { $candidates += (& py -3.12 -c "import sys; print(sys.executable)" 2>$null) } catch {}
    }
    $candidates += (Get-Command python -ErrorAction SilentlyContinue | ForEach-Object { $_.Source })
    $candidates += @("C:\Python312\python.exe")
    foreach ($c in $candidates) {
        $c = "$c".Trim()
        if ([string]::IsNullOrWhiteSpace($c) -or -not (Test-Path $c)) { continue }
        $v = & $c -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')" 2>$null
        if ($v -eq "3.12") { return $c }
    }
    throw "未找到 Python 3.12。请先安装 Python 3.12.x，并确保 py -3.12 或 python 可用。"
}

$venvDir = Join-Path $root ".venv"
$venvPy = Join-Path $venvDir "Scripts\python.exe"
if ($Recreate -and (Test-Path $venvDir)) {
    Remove-Item -Recurse -Force $venvDir
}
if (-not (Test-Path $venvPy)) {
    $py312 = Get-Python312
    Write-Host "使用 Python: $py312"
    & $py312 -m venv $venvDir
}

& $venvPy -m pip install --upgrade pip
& $venvPy -m pip install -r (Join-Path $root "requirements-dev.txt")
& $venvPy -m pip check
& $venvPy (Join-Path $root "scripts\check_env.py")
