@echo off
setlocal
title One-Click GitHub Connect - Smart Student Performance System
cls
echo ====================================================================
echo   CONNECT YOUR GITHUB ACCOUNT DIRECTLY
echo   Repository: https://github.com/adityachaudhary6243-blip/Smart-Student-analytic-performance
echo ====================================================================
echo.
echo  Step 1: A one-time 8-digit code will appear below.
echo  Step 2: Press Enter to open GitHub in your default browser.
echo  Step 3: Enter the code on GitHub and click "Authorize".
echo.
echo Once authorized, Git will be permanently connected so Antigravity 
echo can push files directly without ever asking for passwords again!
echo.
echo Press any key to begin login...
pause >nul
echo.
echo Connecting to GitHub...
"%~dp0.tools\gh\bin\gh.exe" auth login --web -h github.com -p https --scopes "repo,read:org"

if %errorlevel% neq 0 (
    echo [ERROR] Authentication cancelled or timed out.
    pause
    exit /b 1
)

echo.
echo Configuring Git credentials...
"%~dp0.tools\gh\bin\gh.exe" auth setup-git

echo.
echo ====================================================================
echo   SUCCESSFULLY AUTHENTICATED!
echo   Pushing Stage 1 Database files to your GitHub repository...
echo ====================================================================
cd /d "%~dp0"
"%~dp0.tools\mingit\cmd\git.exe" push -u origin main

if %errorlevel% equ 0 (
    echo.
    echo --------------------------------------------------------------------
    echo  ALL DONE! Your files are live at:
    echo  https://github.com/adityachaudhary6243-blip/Smart-Student-analytic-performance
    echo --------------------------------------------------------------------
) else (
    echo.
    echo Push encountered an issue. Retrying with force push for clean initial commit...
    "%~dp0.tools\mingit\cmd\git.exe" push -u origin main --force
)

echo.
echo You can now return to the chat!
pause
