@echo off
setlocal

REM Create Professional Windows Installer for BlockCementPOS
echo ========================================
echo Block & Cement POS Installer Creator
echo ========================================

REM Check if Inno Setup is installed
where iscc >nul 2>&1
if errorlevel 1 (
    echo ERROR: Inno Setup Compiler not found!
    echo Please install Inno Setup from: https://jrsoftware.org/isinfo.php
    echo Make sure to add it to your PATH or install to default location.
    pause
    exit /b 1
)

REM Check if the executable exists
if not exist "dist\BlockCementPOS.exe" (
    echo ERROR: BlockCementPOS.exe not found in dist folder!
    echo Please run build_windows.bat first to create the executable.
    pause
    exit /b 1
)

REM Create installer output directory
if not exist "installer_output" mkdir installer_output

echo Building installer...
echo.

REM Compile the installer
iscc "BlockCementPOS_Setup.iss"

if errorlevel 1 (
    echo.
    echo ERROR: Failed to create installer!
    pause
    exit /b 1
)

echo.
echo ========================================
echo SUCCESS: Installer created successfully!
echo ========================================
echo.
echo Installer location: installer_output\BlockCementPOS_Setup.exe
echo.
echo The installer includes:
echo - BlockCementPOS.exe (main application)
echo - Database file (blocks_cement.db)
echo - Icons and documentation
echo - Start Menu shortcuts
echo - Desktop shortcut (optional)
echo - Automatic uninstaller
echo.
echo You can now distribute BlockCementPOS_Setup.exe to install on any Windows computer.
echo.
pause
