@echo off
rem Optional: serves this folder at http://localhost:8000 (double-clicking index.html also works).
cd /d "%~dp0"
echo Smoke Portrait: open http://localhost:8000 in your browser. Press Ctrl+C to stop.
start "" http://localhost:8000
py -m http.server 8000 --bind 127.0.0.1 2>nul || python -m http.server 8000 --bind 127.0.0.1
