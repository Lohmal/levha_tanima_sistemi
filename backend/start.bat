@echo off
echo Backend baslatiliyor...
cd /d "%~dp0"
pip install -r requirements.txt -q
python -m uvicorn main:app --host 0.0.0.0 --port 8000 --reload
pause
