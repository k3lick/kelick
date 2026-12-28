# Kelick installer for Windows PowerShell.
#   irm https://raw.githubusercontent.com/k3lick/kelick/main/install.ps1 | iex
# If script execution is blocked, run once in your own PowerShell:
#   Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
# Idempotent: re-running upgrades in place. Installs from PyPI over HTTPS.
$ErrorActionPreference = "Stop"

$python = Get-Command py -ErrorAction SilentlyContinue
if ($python) {
    & py -m pip install --user --upgrade kelick
} elseif (Get-Command python -ErrorAction SilentlyContinue) {
    & python -m pip install --user --upgrade kelick
} elseif (Get-Command winget -ErrorAction SilentlyContinue) {
    Write-Host "Python not found. Installing Python via winget..."
    winget install --id Python.Python.3.12 -e --accept-source-agreements --accept-package-agreements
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
