@echo off
title Karen setup
rem One click: installs Python 3.12 inside this folder, Karen's packages and models (~2.5 GB, 10-20 min the first
rem time), then asks a few questions. Safe to run again: finished steps are skipped.
rem (No ( ) blocks below: a folder like "C:\Program Files (x86)\Karen" would end them early.)
cd /d "%~dp0" || goto :fail
set "UV=%~dp0tools\uv.exe"
set "UV_PYTHON_INSTALL_DIR=%~dp0.python"
set "UV_LINK_MODE=copy"
set "UV_CACHE_DIR=%~dp0.uv-cache"
set "PATH=%~dp0tools;%PATH%"
echo.
echo   Setting up Karen in %~dp0
echo   Keep this window open. The first run downloads about 2.5 GB.
echo.
if /i "%PROCESSOR_ARCHITECTURE%"=="AMD64" goto :arch_ok
if /i "%PROCESSOR_ARCHITEW6432%"=="AMD64" goto :arch_ok
echo   Karen needs 64-bit Windows on an Intel or AMD processor (x64). This PC reports "%PROCESSOR_ARCHITECTURE%".
echo   Windows on ARM and 32-bit Windows are not supported yet.
pause
exit /b 1
:arch_ok
echo "%~dp0" | find /i "OneDrive" >nul && call :onedrive
if not exist "%SystemRoot%\System32\msvcp140.dll" call :vcwarn
reg query "HKLM\SOFTWARE\WOW6432Node\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}" >nul 2>nul || reg query "HKCU\Software\Microsoft\EdgeUpdate\Clients\{F3017226-FE2A-4295-8BDF-00C3A9A7E4C5}" >nul 2>nul || call :wv2warn
if exist "%UV%" goto :have_uv
echo [0/5] Getting uv, the installer tool (a git clone or "Download ZIP" doesn't include it)
rem UV_UNMANAGED_INSTALL (astral.sh/uv/install.ps1): put uv.exe straight into this folder, don't touch PATH
set "UV_UNMANAGED_INSTALL=%~dp0tools"
powershell -NoProfile -ExecutionPolicy Bypass -c "irm https://astral.sh/uv/install.ps1 | iex"
set "UV_UNMANAGED_INSTALL="
if not exist "%UV%" goto :nouv
:have_uv
if exist .venv\Scripts\python.exe goto :have_python
echo [1/5] Python 3.12
"%UV%" venv --python 3.12 --python-preference only-managed .venv || goto :fail
:have_python
echo [2/5] Karen's packages
"%UV%" pip install --python .venv\Scripts\python.exe -r requirements.txt || goto :fail
echo [3/5] Voice, speech, face and hand models
.venv\Scripts\python.exe scripts\download_models.py || goto :fail
echo [4/5] Google tools (Gmail, Calendar) - cached for offline start
"%UV%" tool run --quiet --python cpython-3.12-windows-x86_64-none workspace-mcp@1.30.1 --help >nul 2>nul
echo [5/5] Your details, keys and a microphone check
.venv\Scripts\python.exe scripts\setup_wizard.py || goto :wizardfail
echo.
echo Setup done. Start Karen with START_KAREN.bat
pause
exit /b 0

:vcwarn
echo   Note: the Microsoft Visual C++ runtime looks missing; Karen's speech and wake models need it.
echo   Install it with:  winget install Microsoft.VCRedist.2015+.x64
echo   or from https://aka.ms/vs/17/release/vc_redist.x64.exe   Continuing anyway...
echo.
exit /b 0

:onedrive
echo   Warning: this folder is inside OneDrive. Syncing slows setup and can lock Karen's model files.
echo   Better: move the Karen folder to something like C:\OpenKaren, then run SETUP.bat again. Continuing anyway...
echo.
exit /b 0

:wv2warn
echo   Note: Microsoft Edge WebView2 looks missing; Karen's window needs it (it ships with Windows 11 and Edge).
echo   If the window stays blank, install it from https://developer.microsoft.com/microsoft-edge/webview2/
echo.
exit /b 0

:nouv
echo.
echo Could not download uv (needs an internet connection). Install it by hand, then run SETUP.bat again:
echo   winget install --id astral-sh.uv     or download uv.exe from https://github.com/astral-sh/uv/releases
echo   and put uv.exe and uvx.exe in the tools folder next to this file.
pause
exit /b 1

:wizardfail
echo.
echo The questions stopped with an error - see the message above. Karen is installed: run CHANGE_SETTINGS.bat to finish.
pause
exit /b 1

:fail
echo.
echo Setup stopped - see the message above. Check your internet connection and run SETUP.bat again.
pause
exit /b 1
