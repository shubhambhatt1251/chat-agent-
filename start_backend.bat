@echo off
echo ============================================
echo   Titanic Chat Agent - Setup Script
echo ============================================
echo.

REM Get Python path
where py >nul 2>nul
if %ERRORLEVEL% equ 0 (
    set PYTHON=py
) else (
    where python >nul 2>nul
    if %ERRORLEVEL% equ 0 (
        set PYTHON=python
    ) else (
        echo ERROR: Python not found. Please install Python 3.10+
        pause
        exit /b 1
    )
)

echo [1/3] Generating Titanic dataset...
%PYTHON% setup_data.py
if %ERRORLEVEL% neq 0 (
    echo ERROR: Failed to generate dataset
    pause
    exit /b 1
)

echo.
echo [2/3] Checking .env file...
if not exist ".env" (
    copy .env.example .env
    echo WARNING: Created .env from template. Please edit .env and add your GROQ_API_KEY
    notepad .env
    pause
)

echo.
echo [3/3] Starting Backend Server...
echo The backend will start on http://localhost:8000
echo Open a NEW terminal and run: %PYTHON% -m streamlit run frontend/app.py
echo.
%PYTHON% -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
