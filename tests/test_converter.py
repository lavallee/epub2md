#!/usr/bin/env python3
import unittest
import tempfile
import shutil
from pathlib import Path

from epub2md.converter import EPUBToMarkdownConverter


class TestEPUBToMarkdownConverter(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.converter = EPUBToMarkdownConverter(
            output_base_dir=self.temp_dir,
            single_file=False,
            preserve_structure=True
        )

    def tearDown(self):
        shutil.rmtree(self.temp_dir)

    def test_sanitize_filename(self):
        test_cases = [
            ("My Book: Title", "my_book_title"),
            ("Book/With\\Slashes", "book_with_slashes"),
            ("Book   With   Spaces", "book_with_spaces"),
            ("", "untitled"),
            ("A" * 150, "a" * 100)  # Test max_length
        ]

        for input_name, expected in test_cases:
            with self.subTest(input_name=input_name):
                result = self.converter.sanitize_filename(input_name)
                self.assertEqual(result, expected)

    def test_converter_initialization(self):
        self.assertEqual(self.converter.output_base_dir, Path(self.temp_dir))
        self.assertFalse(self.converter.single_file)
        self.assertTrue(self.converter.preserve_structure)

    def test_single_file_mode(self):
        converter = EPUBToMarkdownConverter(single_file=True)
        self.assertTrue(converter.single_file)

    def test_convert_nonexistent_file(self):
        success, message = self.converter.convert_epub("nonexistent.epub")
        self.assertFalse(success)
        self.assertIn("File not found", message)

    def test_convert_non_epub_file(self):
        # Create a temporary non-EPUB file
        temp_file = Path(self.temp_dir) / "test.txt"
        temp_file.write_text("Not an EPUB file")

        success, message = self.converter.convert_epub(str(temp_file))
        self.assertFalse(success)
        self.assertIn("Not an EPUB file", message)


if __name__ == '__main__':
    unittest.main()