@echo off
setlocal
title Push Database to GitHub - Smart Student Performance System
cls
echo ====================================================================
echo   SMART STUDENT PERFORMANCE & ANALYTICS SYSTEM
echo   Push Database Architecture (Stage 1) to GitHub
echo   Repository: https://github.com/adityachaudhary6243-blip/Smart-Student-analytic-performance
echo ====================================================================
echo.
echo GitHub requires a Personal Access Token (PAT) for HTTPS authentication.
echo If you don't have one:
echo 1. Go to: https://github.com/settings/tokens
echo 2. Click "Generate new token (classic)"
echo 3. Check "repo" scope and generate
echo.
set /p TOKEN="Paste your GitHub Token here and press Enter: "

if "%TOKEN%"=="" (
    echo [ERROR] No token provided. Exiting.
    pause
    exit /b 1
)

echo.
echo [1/2] Connecting to GitHub remote...
cd /d "%~dp0"
.tools\mingit\cmd\git.exe push https://%TOKEN%@github.com/adityachaudhary6243-blip/Smart-Student-analytic-performance.git main

if %errorlevel% equ 0 (
    echo.
    echo ====================================================================
    echo  SUCCESS! Stage 1 Database files have been pushed to your repo!
    echo  URL: https://github.com/adityachaudhary6243-blip/Smart-Student-analytic-performance
    echo ====================================================================
) else (
    echo.
    echo [ERROR] Push failed. Please check that your token has "repo" scope.
)

echo.
pause
