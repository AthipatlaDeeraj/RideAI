@echo off
echo ========================================
echo Stopping Ride Aggregator Services
echo ========================================
echo.

echo Stopping all Python servers...
taskkill /F /IM python.exe 2>nul
if %errorlevel% equ 0 (
    echo   - Python servers stopped
) else (
    echo   - No Python servers running
)

echo Stopping all Node servers...
taskkill /F /IM node.exe 2>nul
if %errorlevel% equ 0 (
    echo   - Node servers stopped
) else (
    echo   - No Node servers running
)

echo.
echo Verifying ports are free...
timeout /t 2 /nobreak >nul

for %%p in (5173 8000 8001 8002 8003 8004 8005 9000) do (
    netstat -ano | findstr ":%%p " >nul 2>&1
    if %errorlevel% equ 0 (
        echo   - Port %%p: Still in use, attempting cleanup...
        for /f "tokens=5" %%a in ('netstat -ano ^| findstr ":%%p "') do (
            taskkill /F /PID %%a 2>nul
        )
    ) else (
        echo   - Port %%p: Free
    )
)

echo.
echo ========================================
echo All servers stopped successfully!
echo ========================================
echo.
echo Press any key to exit...
pause >nul
