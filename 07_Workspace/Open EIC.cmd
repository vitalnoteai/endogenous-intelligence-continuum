@echo off
rem Double-click this file to start EIC on Windows. It opens in the browser. Close this window to stop it.
setlocal
cd /d "%~dp0"
set "HOME_OF_IT=%LOCALAPPDATA%\EIC\workspace-venv"
set "PY=%HOME_OF_IT%\Scripts\python.exe"
if exist "%PY%" goto packages
echo Setting EIC up. This happens once and takes a minute or two.
py -3 -m venv "%HOME_OF_IT%" 2>nul || python -m venv "%HOME_OF_IT%"
if not exist "%PY%" (
  echo Python is missing. Install it from https://www.python.org/downloads/ and start this file again.
  pause
  exit /b 1
)
:packages
"%PY%" -c "import fastapi, httpx, numpy, pydantic, uvicorn" 2>nul || "%PY%" -m pip install --disable-pip-version-check -r requirements.txt
"%PY%" -B -m bridge.server %*
if errorlevel 1 pause
