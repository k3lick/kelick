$ErrorActionPreference = 'Stop'
# Installs the published PyPI wheel over HTTPS, pinned by version.
# Publish route: free Chocolatey community account, then
#   choco pack kelick.nuspec; choco push kelick.1.4.0.nupkg --source https://push.chocolatey.org/
# Moderation review applies before it goes public.
$wheel = 'https://files.pythonhosted.org/packages/f5/46/6fc758fdcdc9869ff9bc876bcdbc8bf22dcef6991f8387e6b5f48214413f/kelick-1.4.0-py3-none-any.whl'
$checksum = 'a73447a5e28a6fa2bd04a8635dfd46225f2cedfdbb45fb547d25449aee84de67'
$toolsDir = Split-Path -Parent $MyInvocation.MyCommand.Definition
$file = Join-Path $toolsDir 'kelick-1.4.0-py3-none-any.whl'
Get-ChocolateyWebFile -PackageName 'kelick' -FileFullPath $file -Url $wheel -Checksum $checksum -ChecksumType 'sha256'
& py -m pip install --upgrade $file
if ($LASTEXITCODE -ne 0) { throw 'pip install failed' }
Write-Host "Done. Run: kelick"
