#!/bin/bash
# Build script for Mac .app bundle

echo "Building Mac .app bundle..."

# Use Homebrew Python (preferred) or system Python as fallback
if [ -f "/opt/homebrew/bin/python3" ]; then
    PYTHON="/opt/homebrew/bin/python3"
elif [ -f "/usr/bin/python3" ]; then
    PYTHON="/usr/bin/python3"
else
    echo "Error: Python 3 not found."
    exit 1
fi

# Check if Python has tkinter support
if ! $PYTHON -c "import tkinter" 2>/dev/null; then
    echo "Error: Python does not have tkinter support."
    echo "For Homebrew Python, install tkinter with: brew install python-tk"
    exit 1
fi

# Install PyInstaller for the Python with tkinter (use --break-system-packages if needed)
if ! $PYTHON -m pip show pyinstaller &>/dev/null; then
    echo "Installing PyInstaller..."
    $PYTHON -m pip install --break-system-packages pyinstaller 2>/dev/null || \
    $PYTHON -m pip install --user pyinstaller 2>/dev/null || \
    $PYTHON -m pip install pyinstaller
fi

# Clean previous builds
echo "Cleaning previous builds..."
rm -rf build dist *.spec

# Build the application using the Python with tkinter
echo "Building application with $PYTHON (tkinter support)..."
$PYTHON -m PyInstaller --name="EMLAttachmentExtractor-Mac" \
    --windowed \
    --onedir \
    --hidden-import=extract_attachments \
    --hidden-import=_tkinter \
    --collect-all tkinter \
    extract_attachments_gui.py

# Create .app bundle (PyInstaller on Mac creates .app automatically with --windowed)
if [ -d "dist/EMLAttachmentExtractor-Mac.app" ]; then
    echo "Success! Application built: dist/EMLAttachmentExtractor-Mac.app"
    echo "You can now distribute this .app file to Mac users."
else
    echo "Warning: .app bundle not found. Check dist/ directory."
fi
