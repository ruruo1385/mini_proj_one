@echo off
setlocal
cd /d "%~dp0"

set "PYTHON_EXE=C:\ProgramData\anaconda3\envs\myenv\python.exe"

echo ============================================
echo MoviePosterQuiz EXE Build
echo ============================================
echo.

if not exist "%PYTHON_EXE%" (
    echo ERROR: Python was not found.
    echo %PYTHON_EXE%
    echo Check the Python path in README.md.
    echo.
    pause
    exit /b 1
)

if not exist "app.py" (
    echo ERROR: app.py was not found.
    pause
    exit /b 1
)

if not exist "poster.csv" (
    echo ERROR: poster.csv was not found.
    pause
    exit /b 1
)

if not exist "build_exe.py" (
    echo ERROR: build_exe.py was not found.
    pause
    exit /b 1
)

echo [1/2] Installing or updating PyInstaller
"%PYTHON_EXE%" -m pip install --upgrade pyinstaller pyinstaller-hooks-contrib

if errorlevel 1 (
    echo.
    echo ERROR: PyInstaller installation failed.
    echo Check README.md.
    pause
    exit /b 1
)

echo.
echo [2/2] Building SSL-enabled EXE
"%PYTHON_EXE%" build_exe.py

if errorlevel 1 (
    echo.
    echo ERROR: EXE build failed.
    echo Check the error message and README.md.
    pause
    exit /b 1
)

echo.
echo ============================================
echo BUILD COMPLETE
echo ============================================
echo %CD%\dist\MoviePosterQuiz.exe
echo.
pause
exit /b 0
