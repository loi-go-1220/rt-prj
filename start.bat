@echo off
echo ========================================
echo  Resume Tailoring System - Starting...
echo ========================================
echo.

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Change to project directory
cd myproject

echo Starting Django development server...
echo.
echo Open your browser and go to: http://127.0.0.1:8000/
echo.
echo Press Ctrl+C to stop the server
echo.

REM Start server
python manage.py runserver
