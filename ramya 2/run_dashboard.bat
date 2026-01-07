@echo off
echo Installing dependencies...
pip install -r requirements.txt
if %errorlevel% neq 0 (
    echo Error installing dependencies. Please check your internet connection.
    pause
    exit /b
)

echo.
echo Starting HR Analytics Dashboard (Dash)...
python app.py
pause
