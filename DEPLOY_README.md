# Block & Cement POS – Deployment Guide

## Prerequisites

- Windows 10/11
- Python 3.11+ installed and on PATH (recommended)

## Setup (Development/Run from source)

1. Open PowerShell in the project folder.
2. Create and activate a virtual environment:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```
3. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
4. Run the app:
   ```powershell
   py main.py
   ```

## Database

- SQLite file: `blocks_cement.db` (created/updated on first run).
- Safety: WAL mode and foreign keys are enabled automatically at connect time.
- Backup: Make a copy of `blocks_cement.db` while the app is closed (or copy `blocks_cement.db` and `blocks_cement.db-wal` if open).

## Logging

- File: `pos.log`
- Rotating logs (1 MB, keep last 5 files). Good for support diagnostics.

## Build a single-file EXE (Windows)

1. Ensure the venv is active and requirements installed.
2. Install PyInstaller (already in requirements, but you can ensure latest):
   ```powershell
   pip install pyinstaller
   ```
3. Build:
   ```powershell
   pyinstaller --noconfirm --onefile --windowed --name "BlockCementPOS" main.py
   ```
4. The executable will be in `dist\BlockCementPOS.exe`.
5. Distribute the EXE together with an initialized `blocks_cement.db` (or let the app create it on first run).

## Admin Notes

- Default admin user is created on first run if none exists:
  - username: `admin`
  - password: `admin123`
    Change it immediately in the Account screen (click the user icon in the sidebar).
- If you ever need to reset a user’s password and cannot log in, you can edit the DB or create a temporary admin user via a small script that uses `DatabaseHandler.update_password`.

## Troubleshooting

- If the UI fails to open, run from a terminal to read the console output.
- Check `pos.log` for errors; provide it when asking for support.
- If packaging fails, ensure your antivirus is not blocking PyInstaller and that you’re using a supported Python version.\*\*\* End Patch```} />
