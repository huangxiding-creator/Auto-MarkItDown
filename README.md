# Auto-MarkItDown

<div align="center">

![Auto-MarkItDown](https://img.shields.io/badge/version-1.1.0-cyan?style=for-the-badge)
![Python](https://img.shields.io/badge/python-3.10+-blue?style=for-the-badge&logo=python)
![License](https://img.shields.io/badge/license-MIT-green?style=for-the-badge)

**A powerful, multi-threaded batch converter for transforming files into Markdown format**

[Features](#features) • [Installation](#installation) • [Usage](#usage) • [GUI Mode](#gui-mode) • [Supported Formats](#supported-formats)

</div>

---

## Overview

Auto-MarkItDown is a robust batch converter built on Microsoft's [MarkItDown](https://github.com/microsoft/markitdown) library. It converts various document formats (PDF, DOCX, PPTX, images, etc.) to Markdown with support for multi-threaded parallel processing.

### ✨ Key Features

- 🚀 **Multi-threaded Processing** - Convert multiple files simultaneously
- 🎯 **Recursive Directory Scanning** - Process entire directory trees
- 📊 **Real-time Progress Tracking** - Visual progress display
- 🛡️ **Graceful Error Handling** - Skip unsupported formats without crashing
- 💻 **Dual Mode Operation** - Both CLI and modern GUI interface
- 🎨 **Cyberpunk-themed GUI** - Tech-inspired dark interface with neon accents

---

## Installation

### Requirements
- Python 3.10 or higher
- pip package manager

### Install Dependencies

```bash
pip install markitdown python-docx python-pptx openpyxl pdfplumber Pillow reportlab
```

Or install from requirements file:

```bash
pip install -r requirements.txt
```

---

## Usage

### GUI Mode (Default)

Simply run the script without arguments to launch the GUI:

```bash
python markitdown_batch.py
```

Or explicitly use the `--gui` flag:

```bash
python markitdown_batch.py --gui
```

**GUI Features:**
- 🖱️ **Input directory selection** with browse button
- ⚙️ **Configurable parameters** (thread count, skip existing files, etc.)
- 📊 **Real-time progress bar** with percentage display
- 📜 **Live conversion log** with color-coded messages
- 🎛️ **One-click start/stop** controls

### CLI Mode

```bash
# Basic usage - convert all files in Input directory
python markitdown_batch.py Input

# Specify custom thread count
python markitdown_batch.py Input --workers 16

# Dry run to preview conversions
python markitdown_batch.py Input --dry-run

# Re-convert files that already have .md counterparts
python markitdown_batch.py Input --no-skip-existing

# Verbose logging
python markitdown_batch.py Input --verbose

# Specify output directory
python markitdown_batch.py Input -o Output
```

### Command-Line Options

```
positional arguments:
  input_dir             Input directory containing files to convert (default: Input)

options:
  -h, --help            Show help message and exit
  -o, --output OUTPUT   Output directory (default: same as input directory)
  -w, --workers WORKERS  Maximum number of parallel workers (default: 8)
  --no-skip-existing    Re-convert files that already have .md counterpart
  --dry-run             Preview conversions without actual conversion
  -v, --verbose         Enable verbose output
  --chunk-size CHUNK_SIZE
                        Number of files to process per batch (default: 100)
  --gui                 Launch GUI mode instead of CLI
```

---

## Supported Formats

| Format | Extension | Support Level |
|--------|-----------|---------------|
| **Documents** | | |
| PDF | `.pdf` | ✅ Full |
| Word | `.docx`, `.doc` | ✅ Full |
| PowerPoint | `.pptx`, `.ppt` | ✅ Full |
| Excel | `.xlsx`, `.xls` | ✅ Full |
| CSV | `.csv` | ✅ Full |
| **Images** | | |
| PNG | `.png` | ⚠️ OCR (may not extract text) |
| JPEG | `.jpg`, `.jpeg` | ⚠️ OCR (may not extract text) |
| **Text & Code** | | |
| Text | `.txt` | ✅ Full |
| HTML | `.html`, `.htm` | ✅ Full |
| XML | `.xml` | ✅ Full |
| JSON | `.json` | ✅ Full |
| **Archives** | | |
| ZIP | `.zip` | ✅ Iterates contents |
| **E-books** | | |
| EPUB | `.epub` | ✅ Full |

---

## Output

Converted files are saved in the same location as the source files with `.md` extension added:

```
Input/
├── document.pdf
├── document.pdf.md       ← Converted
├── presentation.pptx
└── presentation.pptx.md   ← Converted
```

---

## Project Structure

```
Auto-MarkItDown/
├── markitdown_batch.py    # Main CLI application
├── gui.py                  # GUI mode application
├── requirements.txt        # Python dependencies
├── README.md               # This file
└── Input/                  # Example input directory
```

---

## Examples

### Example 1: Basic Conversion

```bash
python markitdown_batch.py Input
```

Output:
```
============================================================
Conversion Summary
============================================================
Total files found:        21
Successfully converted:   15
Skipped:                  0
Unsupported formats:      1
Failed:                   5
Success rate:             71.4%
Duration:                 229.69 seconds
============================================================
```

### Example 2: High-Performance Conversion

```bash
python markitdown_batch.py /path/to/large/directory --workers 32
```

### Example 3: Preview Mode

```bash
python markitdown_batch.py Input --dry-run
```

---

## GUI Mode Screenshot

The GUI features a modern, cyberpunk-themed interface:

```
┌─────────────────────────────────────────────────────────┐
│  🔥 Auto-MarkItDown  Batch File Converter              │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  📁 Input Directory:  [__________________] [Browse...]     │
│                                                         │
│  ⚙️ Thread Count:     [━━━━━━━━●━━━━] 16                  │
│                                                         │
│  ☑ Skip existing .md files    ☐ Verbose logging         │
│  ☐ Dry run mode                                       │
│                                                         │
│  📊 Progress                                             │
│  [████████████████░░░░░░░] 75%                         │
│  Processing: 15/20 files (75.0%)                        │
│                                                         │
│  📜 Conversion Log                                        │
│  ┌─────────────────────────────────────────────────┐   │
│  │ [INF] Starting conversion...                    │   │
│  │ [SUC] ✓ Converted: document.pdf                │   │
│  │ [SUC] ✓ Converted: presentation.pptx           │   │
│  │ [WRN] Skipping: image.png (no content)           │   │
│  └─────────────────────────────────────────────────┘   │
│                                                         │
│  [🚀 Start]  [⏹ Stop]  [📁 Open Output]                  │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## Troubleshooting

### Issue: "MarkItDown not installed"

**Solution:**
```bash
pip install markitdown
```

### Issue: Images show "No content extracted"

**Solution:** This is expected for images without clear text. The OCR feature requires additional dependencies and may not work on all images.

### Issue: "FontBBox warnings" during PDF conversion

**Solution:** These are informational warnings from the PDF parsing library and do not affect the conversion results. They can be safely ignored.

---

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

---

## License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## Acknowledgments

Built with [Microsoft MarkItDown](https://github.com/microsoft/markitdown)

---

<div align="center">

**[⬆ Back to Top](#auto-markitdown)**

Made with 🔥 by [huangxiding-creator](https://github.com/huangxiding-creator)

</div>
