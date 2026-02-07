# EML Attachment Extractor

A Python tool to extract attachments from EML files exported from Thunderbird. Creates organized folder structure with one folder per email and generates a comprehensive log file.

## Features

- **Simple GUI**: Easy-to-use graphical interface (no command-line needed)
- **Standalone Executables**: Works without Python installed (Mac .app, Windows .exe, Linux binary)
- **Organized Output**: Creates one folder per EML file with all attachments inside
- **Resume Capability**: Skips already processed files (use `--force` to reprocess)
- **Comprehensive Logging**: Real-time logging to timestamped log file
- **Error Recovery**: Handles partial failures, corrupted files, and edge cases
- **Flexible Options**: Support for recursive scanning, inline attachments, metadata extraction, and more

## Requirements

### For End Users (Using Executables):
- **No Python installation needed!** Executables are self-contained
- Mac: macOS 10.13 or later
- Windows: Windows 7 or later
- Linux: Most modern distributions

### For Developers (Using Python Scripts):
- Python 3.7 or higher
- No external dependencies (uses only Python standard library)

## Installation

### Option 1: Download Executable (Recommended for Non-Technical Users)

1. Download the executable for your operating system:
   - **Mac**: `EMLAttachmentExtractor-Mac.app`
   - **Windows**: `EMLAttachmentExtractor-Windows.exe`
   - **Linux**: `EMLAttachmentExtractor-Linux`
2. Double-click to run (Mac/Windows) or make executable and run (Linux)
3. No installation or Python required!

### Option 2: Use Python Script (For Advanced Users)

1. Clone or download this repository
2. Ensure Python 3.7+ is installed
3. No additional packages needed!

## Usage

### GUI Mode (Easiest)

**Using Executable:**
- Double-click `EMLAttachmentExtractor-Mac.app` (Mac) or `EMLAttachmentExtractor-Windows.exe` (Windows)
- Or run: `python extract_attachments_gui.py`

**GUI Features:**
- Click "Browse..." to select input and output folders
- Check/uncheck options as needed
- Click "Extract Attachments" to start
- Watch progress in real-time
- Click "Open Output Folder" when done

### Command-Line Mode

### Basic Usage

```bash
# Default: processes EML files from ./eml_files/ folder
python extract_attachments.py
```

### Common Options

```bash
# Specify input folder
python extract_attachments.py --input ./my_eml_files/

# Specify output folder
python extract_attachments.py --input ./eml_files/ --output ./my_output/

# Force reprocess already extracted files
python extract_attachments.py --input ./eml_files/ --force

# Recursively scan subdirectories
python extract_attachments.py --input ./eml_files/ --recursive

# Include inline attachments (embedded images)
python extract_attachments.py --input ./eml_files/ --include-inline

# Save email metadata (subject, sender, date)
python extract_attachments.py --input ./eml_files/ --metadata

# Verbose logging (detailed information)
python extract_attachments.py --input ./eml_files/ --verbose
```

### Combined Example

```bash
python extract_attachments.py \
  --input ./eml_files/ \
  --output ./extracted/ \
  --recursive \
  --metadata \
  --verbose \
  --force
```

## Command-Line Arguments

| Argument | Short | Description |
|----------|-------|-------------|
| `--input` | `-i` | Input folder containing EML files (default: `./eml_files/`) |
| `--output` | `-o` | Output folder for extracted attachments (default: `./extracted_attachments/`) |
| `--force` | `-f` | Force reprocess already extracted files (delete existing folders) |
| `--recursive` | `-r` | Recursively scan subdirectories for EML files |
| `--include-inline` | | Extract inline attachments (embedded images in HTML emails) |
| `--metadata` | `-m` | Save email metadata (subject, sender, date) as metadata.txt |
| `--verbose` | `-v` | Enable verbose logging (detailed information) |

## Output Structure

For each EML file, the script creates:

```
extracted_attachments/
├── output-2024-01-15T10-30-00.log    # Log file with ISO timestamp
├── email_001/                         # Folder per EML file (sanitized name)
│   ├── attachment1.pdf
│   ├── attachment2.xlsx
│   └── metadata.txt                   # (if --metadata flag used)
└── email_002/
    └── attachment3.doc
```

## Log File

The log file is saved in the output folder with format: `output-<ISO-timestamp>.log`

Example log entries:
```
[2024-01-15T10:30:01] Processing: email_001.eml
[2024-01-15T10:30:02] [SUCCESS] email_001.eml
  - Attachments extracted: 3/3
  - Output folder: email_001/
  - Files: report.pdf (2.5 MB), data.xlsx (1.2 MB), image.png (500 KB)
```

## Features & Edge Cases Handled

- ✅ **Resume after crash**: Skips already processed files (unless `--force`)
- ✅ **Partial failures**: Logs as PARTIAL_SUCCESS with details
- ✅ **Duplicate filenames**: Automatically renames (file.pdf, file_1.pdf, file_2.pdf)
- ✅ **Missing filenames**: Generates names from Content-Type
- ✅ **Special characters**: Sanitizes filenames for filesystem compatibility
- ✅ **Large files**: Warns but continues processing (>100MB)
- ✅ **Disk space**: Checks and stops if disk is full
- ✅ **Corrupted EML files**: Logs as FAILED and continues
- ✅ **Empty emails**: Creates empty folder, logs as SUCCESS
- ✅ **Inline attachments**: Optional extraction with `--include-inline`
- ✅ **Metadata extraction**: Optional with `--metadata` flag

## Examples

### Example 1: Basic Extraction

```bash
python extract_attachments.py --input ./emails/
```

Processes all `.eml` files in `./emails/` folder and extracts attachments to `./extracted_attachments/`.

### Example 2: Resume After Interruption

If the script was stopped or crashed, simply run it again:

```bash
python extract_attachments.py --input ./emails/
```

Already processed files will be skipped automatically. To reprocess everything:

```bash
python extract_attachments.py --input ./emails/ --force
```

### Example 3: Extract Everything

```bash
python extract_attachments.py \
  --input ./emails/ \
  --recursive \
  --include-inline \
  --metadata \
  --verbose
```

This will:
- Scan all subdirectories recursively
- Extract inline attachments (embedded images)
- Save email metadata
- Provide detailed verbose logging

## Troubleshooting

### No EML files found
- Check that the input folder path is correct
- Use `--recursive` if EML files are in subdirectories
- Verify files have `.eml` extension

### Permission errors
- Ensure you have read access to input folder
- Ensure you have write access to output folder

### Disk space issues
- The script will stop immediately if disk runs out of space
- Check available space before running on large email collections

### Corrupted EML files
- Corrupted files are logged as FAILED and the script continues
- Check the log file for specific error messages

## Building Executables

If you want to build executables yourself (for distribution or customization):

### Prerequisites
- Python 3.7+ installed
- PyInstaller installed: `pip install pyinstaller`
- **Linux only**: `binutils` (for `objdump`): `sudo apt install -y binutils`

### Building

**Mac:**
```bash
./build_mac.sh
# Output: dist/EMLAttachmentExtractor-Mac.app
```

**Windows:**
```batch
build_windows.bat
# Output: dist\EMLAttachmentExtractor-Windows.exe
```

**Linux:**
```bash
./build_linux.sh
# Output: dist/EMLAttachmentExtractor-Linux
```

### Automated Building (GitHub Actions)

The repository includes a GitHub Actions workflow that automatically builds executables for all platforms when you create a release tag:

1. Create a git tag: `git tag v1.0.0`
2. Push the tag: `git push origin v1.0.0`
3. GitHub Actions will build Mac, Windows, and Linux executables
4. Download the artifacts from the Actions page

## Distribution

### For End Users

Provide separate downloads for each operating system:
- `EMLAttachmentExtractor-Mac.app` - For macOS users
- `EMLAttachmentExtractor-Windows.exe` - For Windows users
- `EMLAttachmentExtractor-Linux` - For Linux users

Each executable is self-contained and requires no Python installation.

### File Sizes

- Mac .app: ~20-30 MB
- Windows .exe: ~20-30 MB
- Linux executable: ~20-30 MB

The size includes the Python runtime and all required libraries.

## License

This project is licensed under the **MIT License**. See the `LICENSE` file for details.

## Contributing

This is a simple utility script. For improvements or bug reports, please create an issue or submit a pull request.
