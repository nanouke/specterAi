@echo off
echo Starting Spec-Bot Backend (Development Mode)...
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Start the FastAPI server with hot reload
uvicorn main:app --host 0.0.0.0 --port 8000 --reload

pause 