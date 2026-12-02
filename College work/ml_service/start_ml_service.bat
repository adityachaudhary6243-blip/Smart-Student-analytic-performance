
@echo off
title Smart Student Performance - Python ML Service

echo ==========================================
echo STARTING PYTHON ML SERVICE
echo ==========================================
echo Port: 5001
echo Health: http://localhost:5001/health
echo Metrics: http://localhost:5001/metrics
echo ==========================================

cd /d "%~dp0"

python ml_api_server.py

pause
