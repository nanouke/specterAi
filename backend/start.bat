@echo off
echo Starting Spec-Bot Backend...
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Start the FastAPI server
python main.py

pause 