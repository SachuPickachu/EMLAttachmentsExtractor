@echo off
REM Build script for Windows .exe

echo Building Windows .exe...

REM Check if PyInstaller is installed
where pyinstaller >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo Error: PyInstaller is not installed.
    echo Install it with: pip install pyinstaller
    exit /b 1
)

REM Clean previous builds
echo Cleaning previous builds...
if exist build rmdir /s /q build
if exist dist rmdir /s /q dist
if exist *.spec del /q *.spec

REM Build the application
echo Building application...
pyinstaller --name="EMLAttachmentExtractor-Windows" ^
    --windowed ^
    --onefile ^
    --icon=NONE ^
    --hidden-import=extract_attachments ^
    extract_attachments_gui.py

REM Check if build was successful
if exist "dist\EMLAttachmentExtractor-Windows.exe" (
    echo.
    echo Success! Application built: dist\EMLAttachmentExtractor-Windows.exe
    echo You can now distribute this .exe file to Windows users.
) else (
    echo.
    echo Warning: .exe file not found. Check dist\ directory.
)

pause
