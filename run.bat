@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo Creating local Python environment...
  py -3 -m venv .venv
  if errorlevel 1 (echo Install Python 3.11+ and enable the py launcher. & pause & exit /b 1)
)
".venv\Scripts\python.exe" -c "import streamlit, sqlalchemy, plotly, sklearn, reportlab, pymysql" >nul 2>&1
if errorlevel 1 (
  echo Installing/updating dependencies...
  ".venv\Scripts\python.exe" -m pip install -r requirements.txt
  if errorlevel 1 (echo Dependency installation failed. Check Python and your internet connection. & pause & exit /b 1)
)
echo Opening ProfitPulse AI... (first time: register an administrator)
".venv\Scripts\python.exe" -m streamlit run app.py --server.headless false
pause
