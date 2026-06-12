@echo off
title 44th Seed Bot
color 0A

cd /d "%~dp0"

set PYTHON_EXE=

if exist "D:\anaconda\python.exe" set PYTHON_EXE=D:\anaconda\python.exe
if "%PYTHON_EXE%"=="" if exist "%USERPROFILE%\anaconda3\python.exe" set PYTHON_EXE=%USERPROFILE%\anaconda3\python.exe
if "%PYTHON_EXE%"=="" if exist "C:\ProgramData\anaconda3\python.exe" set PYTHON_EXE=C:\ProgramData\anaconda3\python.exe
if "%PYTHON_EXE%"=="" set PYTHON_EXE=python

echo Installing/checking requirements...
"%PYTHON_EXE%" -m pip install -r requirements.txt >nul

"%PYTHON_EXE%" seed_44th_best.py
pause
