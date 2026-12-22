@echo off
cd /d "%~dp0"
echo Installing required dependency if needed...
py -m pip install -r requirements.txt
if errorlevel 1 (
    echo Dependency installation failed.
    pause
    exit /b 1
)
echo.
echo Running unit tests...
py -m unittest discover -s tests -v
if errorlevel 1 (
    echo Tests failed. Scoring report will not be run.
    pause
    exit /b 1
)
echo.
echo Running business scoring report...
py run_scoring.py
echo.
pause
