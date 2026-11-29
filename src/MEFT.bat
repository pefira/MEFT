@echo off
chcp 65001 >nul
setlocal EnableDelayedExpansion

for /f %%a in ('echo prompt $E^| cmd') do set "ESC=%%a"

set "RESET=!ESC![0m"
set "RED=!ESC![91m"
set "GREEN=!ESC![92m"
set "YELLOW=!ESC![93m"
set "BLUE=!ESC![94m"
set "MAGENTA=!ESC![95m"
set "CYAN=!ESC![96m"
set "WHITE=!ESC![97m"
set "GRAY=!ESC![90m"

title MMET - Minecraft External Files Transferer
cls

:START

echo !CYAN!==============================================================
echo !RESET!MMET - Minecraft External Files Transferer
echo !CYAN!==============================================================
echo.
:: echo !GRAY!Made by !MAGENTA!pefiravi!RESET!

echo !GRAY!Installations

echo !GRAY![!Magenta!1!GRAY!] !RESET!Install Mods
echo !GRAY![!Magenta!2!GRAY!] !RESET!Install Resourcepacks
echo !GRAY![!Magenta!3!GRAY!] !RESET!Install Worlds
echo.

echo !GRAY!Transferer

echo !GRAY![!Magenta!4!GRAY!] !RESET!Transfer Files
echo !GRAY![!Magenta!5!GRAY!] !RESET!Receive Files
echo.

set /p "OPTION=!CYAN!>>!GRAY! "

if %OPTION% EQU 1 (
    python download.py %OPTION%
) else if %OPTION% EQU 2 (
    python download.py %OPTION%
) else if %OPTION% EQU 3 (
    python download.py %OPTION%
) else if %OPTION% EQU 4 (
    set /p "OPT=!CYAN!Send which files? (1 MODS 2 RESOURCEPACKS 3 WORLDS) : !GRAY!"
    python server.py !OPT!
) else if %OPTION% EQU 5 (
    set /p "IP=!CYAN!IP : !GRAY!"
    python client.py !IP!
) else (
    cls
    goto START
)

:ENDLESS
set /p "END=!CYAN!End program !GRAY!(Y/N)!CYAN!?!MAGENTA! "

if /i "!END!"=="Y" (
    exit /b
) else if /i "!END!"=="N" (
    cls
    goto START
) else (
    echo !RESET!Invalid option
    goto ENDLESS
)