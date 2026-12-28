@echo off
chcp 65001 >nul
if not exist "%~dp0桌宠.exe" (
 echo 请先在 desktop 目录编译或解压 Windows 版桌宠。
 pause
 exit /b 1
)
start "" "%~dp0桌宠.exe" --photo Claude
start "" "%~dp0桌宠.exe" --photo Gemini
