$ErrorActionPreference = "Stop"
Set-Location (Join-Path $PSScriptRoot "..")
py -3 -m venv .venv-build
if ($LASTEXITCODE -ne 0) { throw "Python 3 necessário." }
$python = ".venv-build\Scripts\python.exe"
& $python -m pip install "pyinstaller==6.16.0"
if ($LASTEXITCODE -ne 0) { throw "Falha na instalação do PyInstaller." }
& $python -m unittest discover -s tests -v
if ($LASTEXITCODE -ne 0) { throw "Testes falharam." }
& $python -m PyInstaller --noconfirm --clean --windowed --onefile --name UrbanMindCalculator app.py
if ($LASTEXITCODE -ne 0) { throw "Falha na compilação." }
$iscc = Join-Path ${env:ProgramFiles(x86)} "Inno Setup 6\ISCC.exe"
if (!(Test-Path $iscc)) { throw "Instale Inno Setup 6 para gerar o instalador. O executável portátil está em dist\UrbanMindCalculator.exe." }
& $iscc packaging\windows-installer.iss
if ($LASTEXITCODE -ne 0) { throw "Falha ao gerar instalador." }
