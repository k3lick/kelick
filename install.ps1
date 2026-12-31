# Kelick installer for Windows PowerShell.
#   irm https://raw.githubusercontent.com/k3lick/kelick/main/install.ps1 | iex
# If script execution is blocked, run once in your own PowerShell:
#   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
# Idempotent: re-running upgrades in place. Installs from PyPI over HTTPS.
$ErrorActionPreference = "Stop"

# Native commands do not stop on $ErrorActionPreference, so every
# pip/winget call below is checked explicitly before claiming Done.
$python = Get-Command py -ErrorAction SilentlyContinue
if ($python) {
    & py -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)"
    if ($LASTEXITCODE -ne 0) { Write-Error "kelick needs Python 3.8 or newer."; exit 1 }
    & py -m pip install --user --upgrade kelick
    if ($LASTEXITCODE -ne 0) { Write-Error "pip install failed (exit $LASTEXITCODE)."; exit 1 }
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    & python -c "import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)"
    if ($LASTEXITCODE -ne 0) { Write-Error "kelick needs Python 3.8 or newer."; exit 1 }
    & python -m pip install --user --upgrade kelick
    if ($LASTEXITCODE -ne 0) { Write-Error "pip install failed (exit $LASTEXITCODE)."; exit 1 }
} elseif (Get-Command winget -ErrorAction SilentlyContinue) {
    Write-Host "Python not found. Installing Python via winget..."
    winget install --id Python.Python.3.12 -e --accept-source-agreements --accept-package-agreements
    if ($LASTEXITCODE -ne 0) { Write-Error "winget install failed (exit $LASTEXITCODE)."; exit 1 }
    Write-Host "Open a new PowerShell window, then re-run this installer."
    exit 0
} else {
    Write-Error "Install Python 3 from https://www.python.org/downloads/ then run: pip install kelick"
    exit 1
}

if (Get-Command kelick -ErrorAction SilentlyContinue) {
    kelick --version
} else {
    Write-Host "Installed. If 'kelick' is not found, run: py -m kelick"
    Write-Host "Or add your Python Scripts folder to PATH."
}
Write-Host "Done. Run: kelick"
