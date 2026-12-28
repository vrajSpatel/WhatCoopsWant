@echo off
rem Double-click to open the dashboard.
rem To refresh the data first: run.bat "C:\path\to\postings" "C:\another\folder"
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo Setting up, this happens once...
    python -m venv .venv || goto failed
)
if not exist ".venv\installed.txt" (
    ".venv\Scripts\python.exe" -m pip install -q -r requirements.txt || goto failed
    echo done> ".venv\installed.txt"
)

if not "%~1"=="" (
    ".venv\Scripts\python.exe" pipeline.py %* || goto failed
)

".venv\Scripts\python.exe" -m streamlit run dashboard.py
goto :eof

:failed
echo Something went wrong. Check that Python 3.11 or newer is installed and see the message above.
pause
exit /b 1
