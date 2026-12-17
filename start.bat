@echo off
title Reflex Inventory
cd /d "%~dp0"
if not exist rxconfig.py goto wrongfolder

set "VPY=.venv\Scripts\python.exe"
if not exist "%VPY%" goto makevenv
"%VPY%" -c "import sys" >nul 2>&1
if not errorlevel 1 goto checkpackages
echo This .venv is from another computer. Rebuilding it...

:makevenv
if exist .venv rmdir /s /q .venv
if exist .venv goto locked
set "PY="
py -3 -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1 && set "PY=py -3"
if defined PY goto create
python -c "import sys; sys.exit(sys.version_info < (3, 10))" >nul 2>&1 && set "PY=python"
if not defined PY goto nopython

:create
echo Setting up for this computer...
%PY% -m venv .venv
if errorlevel 1 goto failed

:checkpackages
fc /b requirements.txt .venv\installed-requirements.txt >nul 2>&1
if not errorlevel 1 goto run
echo Installing packages. This takes a few minutes the first time...
"%VPY%" -m pip install -r requirements.txt "Pillow>=10"
if errorlevel 1 goto failed
copy /y requirements.txt .venv\installed-requirements.txt >nul

:run
echo.
echo Make sure MySQL is started in XAMPP.
echo When it says "App running", open http://localhost:3000
echo Press Ctrl+C to stop the app.
echo.
"%VPY%" -m reflex run
goto end

:wrongfolder
echo Put start.bat in your project folder, the one that has rxconfig.py in it.
goto end
:locked
echo Could not remove the old .venv. Close VS Code and run start.bat again.
goto end
:nopython
echo Python 3.10 or newer is not installed on this computer.
echo Get it from https://www.python.org/downloads/ and tick "Add python.exe to PATH".
goto end
:failed
echo Setup failed. Take a screenshot of the messages above.
:end
pause
