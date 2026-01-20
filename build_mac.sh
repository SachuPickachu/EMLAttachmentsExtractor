#!/bin/bash
# Build script for Mac .app bundle

echo "Building Mac .app bundle..."

# Check if PyInstaller is installed
if ! command -v pyinstaller &> /dev/null; then
    echo "Error: PyInstaller is not installed."
    echo "Install it with: pip install pyinstaller"
    exit 1
fi

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf build dist *.spec

# Build the application
echo "Building application..."
pyinstaller --name="EMLAttachmentExtractor-Mac" \
    --windowed \
    --onefile \
    --icon=NONE \
    --hidden-import=extract_attachments \
    extract_attachments_gui.py

# Create .app bundle (PyInstaller on Mac creates .app automatically with --windowed)
if [ -d "dist/EMLAttachmentExtractor-Mac.app" ]; then
    echo "Success! Application built: dist/EMLAttachmentExtractor-Mac.app"
    echo "You can now distribute this .app file to Mac users."
else
    echo "Warning: .app bundle not found. Check dist/ directory."
fi
