@echo off
REM Windows icin tek tiklamali baslatici. Bu dosyaya cift tiklayin.
cd /d "%~dp0"
py basla.py 2>nul
if errorlevel 1 python basla.py
pause
