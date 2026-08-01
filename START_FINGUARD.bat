@echo off
setlocal  

rem Limit scientific-library threads to avoid OpenBLAS memory errors
set "OPENBLAS_NUM_THREADS=1"
set "OMP_NUM_THREADS=1"
set "MKL_NUM_THREADS=1"
set "NUMEXPR_NUM_THREADS=1"
set "VECLIB_MAXIMUM_THREADS=1"

setlocal EnableExtensions
cd /d "%~dp0"
title FinGuard AI - Secure Demo Launcher
color 0A

echo =====================================================
echo   FinGuard AI - Bank Demo Ready Proof of Concept
echo   Required runtime: Python 3.12 x64
echo =====================================================
echo.

where py >nul 2>nul
if errorlevel 1 goto :no_launcher

py -3.12 -c "import sys; raise SystemExit(0 if sys.maxsize > 2**32 else 1)" >nul 2>nul
if errorlevel 1 goto :no_python312

if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -c "import sys; raise SystemExit(0 if sys.version_info[:2] == (3,12) and sys.maxsize > 2**32 else 1)" >nul 2>nul
  if errorlevel 1 (
    echo Existing .venv is not Python 3.12 x64. Recreating it...
    rmdir /s /q .venv
  )
)

if not exist ".venv\Scripts\python.exe" (
  echo [1/5] Creating the Python 3.12 virtual environment...
  py -3.12 -m venv .venv || goto :failed
) else (
  echo [1/5] Python 3.12 virtual environment is ready.
)

set "VPY=.venv\Scripts\python.exe"
set "PIP=.venv\Scripts\python.exe -m pip"
set "NEED_INSTALL=0"

if not exist ".venv\requirements.lock" set "NEED_INSTALL=1"
if exist ".venv\requirements.lock" fc /b requirements.txt .venv\requirements.lock >nul 2>nul || set "NEED_INSTALL=1"

if "%NEED_INSTALL%"=="1" (
  echo [2/5] Installing project dependencies...
  %PIP% install --disable-pip-version-check --upgrade pip setuptools wheel || goto :failed
  %PIP% install --disable-pip-version-check --prefer-binary -r requirements.txt || goto :failed
  copy /y requirements.txt .venv\requirements.lock >nul
) else (
  echo [2/5] Project dependencies are already installed.
)

echo [3/5] Running configuration, database, admin, and model checks...
%VPY% scripts\preflight.py || goto :failed

echo [4/5] Opening the application in your browser...
start "" http://127.0.0.1:8501

echo [5/5] FinGuard AI is running. Press Ctrl+C to stop it.
%VPY% -m streamlit run app.py --server.address 127.0.0.1 --server.port 8501
exit /b 0

:no_launcher
echo.
echo ERROR: The Windows Python Launcher was not found.
echo Install Python 3.12 x64 and enable the Python Launcher.
pause
exit /b 2

:no_python312
echo.
echo ERROR: Python 3.12 x64 is not installed.
echo Install it, then reopen this file.
pause
exit /b 3

:failed
echo.
echo ERROR: FinGuard setup or startup did not complete.
echo Review the error above. Do not publish secrets or tokens in screenshots.
pause
exit /b 1

goto :success

:failed
echo.
echo ========================================
echo FinGuard AI startup failed.
echo Check the error shown above.
echo ========================================
pause
exit /b 1

:success
echo.
echo FinGuard AI startup completed.
endlocal
exit /b 0