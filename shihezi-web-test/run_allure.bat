@echo off
setlocal enabledelayedexpansion
set PORT=18080

echo Cleaning port %PORT%...
for /f "tokens=5" %%a in ('netstat -ano ^| findstr :%PORT%') do (
    taskkill /PID %%a /F >nul 2>&1
)

ping -n 2 127.0.0.1 >nul
echo Starting Allure on port %PORT%...
allure serve ./allure-results -p %PORT%
