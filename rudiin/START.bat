@echo off
cd /d "%~dp0"

if exist "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" (
    "%LOCALAPPDATA%\Programs\Python\Python313\python.exe" rudiin.py
) else if exist "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" (
    "%LOCALAPPDATA%\Programs\Python\Python312\python.exe" rudiin.py
) else (
    python rudiin.py
)

if %errorlevel% neq 0 (
    echo.
    echo === FEL: Rudiin kraschade, se ovan ===
    pause
)
