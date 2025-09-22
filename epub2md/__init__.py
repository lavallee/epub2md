"""
EPUB to Markdown Converter

A tool for converting EPUB ebooks to Markdown format with preserved structure,
images, and metadata.
"""

__version__ = "1.0.0"
__author__ = "epub2md"
__email__ = ""

from .converter import EPUBToMarkdownConverter

__all__ = ["EPUBToMarkdownConverter"]