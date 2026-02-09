@echo off
echo Starting the Todo API backend...
cd /d "F:\todoappphase_2\phase2\backend"
python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
pause