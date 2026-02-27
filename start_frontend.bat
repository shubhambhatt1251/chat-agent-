@echo off
echo ============================================
echo   Titanic Chat Agent - Streamlit Frontend
echo ============================================
echo.

where py >nul 2>nul
if %ERRORLEVEL% equ 0 (
    set PYTHON=py
) else (
    set PYTHON=python
)

echo Starting Streamlit frontend on http://localhost:8501
echo Make sure the backend is running first (start_backend.bat)
echo.
%PYTHON% -m streamlit run frontend/app.py
