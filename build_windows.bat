@echo off
setlocal

REM Build BlockCementPOS standalone Windows executable

where py >nul 2>&1
if errorlevel 1 (
  echo Python launcher 'py' not found. Please install Python 3.10+ from python.org.
  exit /b 1
)

echo Upgrading pip...
py -m pip install --upgrade pip || exit /b 1

echo Installing project requirements...
py -m pip install -r requirements.txt || exit /b 1

echo Installing PyInstaller...
py -m pip install pyinstaller || exit /b 1

echo Building executable...
py -m PyInstaller --noconfirm --clean --onefile --windowed --name BlockCementPOS --icon ico.ico --add-data "ico.png;." main.py || exit /b 1

echo.
echo Build complete. Find your EXE at: dist\BlockCementPOS.exe
echo If Windows Defender SmartScreen appears, click 'More info' -> 'Run anyway'.

endlocal


