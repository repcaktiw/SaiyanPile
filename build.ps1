param([string]$PythonPath = 'python', [switch]$OneDir)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
& $PythonPath -m venv .venv-build
if ($LASTEXITCODE -ne 0) { throw 'Nie udało się utworzyć środowiska. Wskaż Python 3.11-3.13 przez -PythonPath.' }
$buildPython = Join-Path $PSScriptRoot '.venv-build/Scripts/python.exe'
& $buildPython -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw 'Instalacja zależności nie powiodła się.' }
& $buildPython -m pytest -q
if ($LASTEXITCODE -ne 0) { throw 'Testy nie przeszły. Przerwano budowanie.' }
if ($OneDir) { $env:SAIYANPILE_ONEDIR = '1' } else { $env:SAIYANPILE_ONEDIR = '0' }
& $buildPython -m PyInstaller --noconfirm SaiyanPile.spec
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller zakończył się błędem.' }
Write-Host 'Gotowe: dist/SaiyanPile.exe (lub dist/SaiyanPile/SaiyanPile.exe dla -OneDir).'
