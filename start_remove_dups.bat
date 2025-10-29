@echo off
REM === Always create and activate venv ===
if not exist venv (
	python -m venv venv
)
call venv\Scripts\activate

REM === Install requirements ===
if not exist requirements.txt (
	echo flask > requirements.txt
)
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

REM === Start Flask app ===
start cmd /k "python rundupapp.py"

REM === Wait for the server to start (increase if needed) ===
timeout /t 6 /nobreak > NUL

REM === Open browser to the app ===
start http://127.0.0.1:5003/
