# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Python package called `epub2md` that converts EPUB ebooks to Markdown format. The project is structured as an installable package with a command-line interface, making it easy to distribute and use as a standalone tool.

## Key Commands

**Development setup:**
```bash
# Install in development mode (editable install)
pip install -e .

# Install from requirements
pip install -r requirements.txt
```

**Package installation:**
```bash
# Install from source
pip install .

# Install from GitHub (when published)
pip install git+https://github.com/your-username/epub_to_md.git
```

**Run the converter:**
```bash
# Using the installed command
epub2md [epub_files...]

# Or as a Python module
python -m epub2md [epub_files...]
```

**Common usage patterns:**
```bash
# Convert single EPUB
epub2md book.epub

# Convert to single file instead of chapter structure
epub2md book.epub --single-file

# Custom output directory
epub2md book.epub --output-dir my_books

# Batch convert multiple files
epub2md *.epub

# Verbose output for debugging
epub2md book.epub --verbose
```

**Testing:**
```bash
# Run test suite
python -m pytest tests/ -v

# Test basic functionality
python -c "from epub2md import EPUBToMarkdownConverter; print('Package imports successfully')"
```

**Build and distribution:**
```bash
# Build package
python -m build

# Install built package
pip install dist/epub2md-1.0.0-py3-none-any.whl
```

## Package Structure

```
epub_to_md/
├── epub2md/              # Main package directory
│   ├── __init__.py       # Package initialization and exports
│   ├── converter.py      # Core EPUBToMarkdownConverter class
│   ├── cli.py           # Command-line interface
│   └── __main__.py      # Module entry point
├── tests/               # Test directory
│   ├── __init__.py
│   └── test_converter.py
├── setup.py             # Package setup (legacy)
├── pyproject.toml       # Modern Python packaging metadata
├── requirements.txt     # Dependencies
├── README.md           # Project documentation
├── LICENSE             # MIT License
└── .gitignore          # Git ignore patterns
```

## Architecture

The tool is built around the `EPUBToMarkdownConverter` class with these key components:

- **EPUB Processing**: Uses `ebooklib` to read EPUB structure and extract content
- **HTML to Markdown**: Leverages `html2text` for content conversion
- **Image Handling**: Extracts and saves images to `images/` subdirectory
- **Structure Preservation**: Maintains chapter organization or outputs single file
- **Metadata Extraction**: Saves book metadata to `metadata.json`
- **CLI Interface**: Provides `epub2md` command with argument parsing

**Output Structure:**
```
output/
  book_title_author/
    README.md           # Table of contents
    metadata.json       # Book metadata
    images/            # Extracted images
    chapters/          # Individual chapter files (unless --single-file)
      01_chapter_name.md
      02_chapter_name.md
    full_book.md       # Single file output (if --single-file)
```

## Dependencies

Required Python packages (defined in requirements.txt and pyproject.toml):
- `EbookLib>=0.18` - EPUB file processing
- `html2text>=2020.1.16` - HTML to Markdown conversion
- `beautifulsoup4>=4.9.0` - HTML parsing and image processing
- `Pillow>=8.0.0` - Image handling
- `lxml>=4.6.0` - XML/HTML parsing backend

## Entry Points

The package provides multiple ways to run the tool:
- `epub2md` command (installed globally)
- `python -m epub2md` (module execution)
- Direct import: `from epub2md import EPUBToMarkdownConverter`