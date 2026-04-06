@echo off
echo Starting Calendar Assistant Backend...
echo.
cd /d "%~dp0"
call env\Scripts\activate.bat
echo Virtual environment activated
echo.
echo Installing/updating dependencies...
pip install -q -r requirements.txt
echo.
echo Starting server on http://localhost:8000
echo.
uvicorn main:app --reload --port 8000
pause
