@echo off
REM Cleanup old test rides from the database
echo.
echo ========================================
echo   Ride Database Cleanup Utility
echo ========================================
echo.
echo This will remove old test rides from the database
echo.
echo Choose an option:
echo   1. Remove rides older than 1 hour
echo   2. Remove ALL rides (Warning!)
echo   3. Cancel
echo.
set /p choice="Enter your choice (1-3): "

if "%choice%"=="1" (
    echo.
    echo Cleaning up old rides...
    python cleanup_rides.py
) else if "%choice%"=="2" (
    echo.
    echo WARNING: This will delete ALL rides!
    python cleanup_rides.py --all
) else (
    echo.
    echo Cleanup cancelled.
)

echo.
pause
