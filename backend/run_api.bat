@echo off
cd /d "%~dp0"

if not exist "venv\Scripts\activate.bat" (
    echo Creating virtual environment...
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate.bat
)

echo Starting Maize Health API on http://0.0.0.0:8000
echo Android emulator: http://10.0.2.2:8000
echo API docs: http://localhost:8000/docs
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
