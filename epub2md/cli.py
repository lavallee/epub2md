#!/usr/bin/env python3
import argparse
import logging
import sys
from pathlib import Path

from .converter import EPUBToMarkdownConverter


def setup_logging(verbose: bool = False):
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(levelname)s - %(message)s'
    )


def main():
    parser = argparse.ArgumentParser(
        description='Convert EPUB files to Markdown format',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''Examples:
  epub2md book.epub                    # Convert single EPUB
  epub2md book1.epub book2.epub        # Convert multiple EPUBs
  epub2md *.epub                       # Convert all EPUBs in directory
  epub2md book.epub --single-file      # Save as single markdown file
  epub2md book.epub --output-dir books # Custom output directory
        '''
    )

    parser.add_argument('epub_files', nargs='+', help='EPUB file(s) to convert')
    parser.add_argument('-o', '--output-dir', default='output',
                       help='Base output directory (default: output)')
    parser.add_argument('-s', '--single-file', action='store_true',
                       help='Save as single markdown file instead of separate chapters')
    parser.add_argument('--no-structure', action='store_true',
                       help='Do not preserve chapter structure')
    parser.add_argument('-v', '--verbose', action='store_true',
                       help='Enable verbose logging')

    args = parser.parse_args()

    setup_logging(args.verbose)
    logger = logging.getLogger(__name__)

    converter = EPUBToMarkdownConverter(
        output_base_dir=args.output_dir,
        single_file=args.single_file,
        preserve_structure=not args.no_structure
    )

    epub_files = []
    for pattern in args.epub_files:
        for file in Path('.').glob(pattern):
            if file.suffix.lower() == '.epub':
                epub_files.append(str(file))

    if not epub_files:
        logger.error("No EPUB files found")
        sys.exit(1)

    logger.info(f"Found {len(epub_files)} EPUB file(s) to convert")

    if len(epub_files) == 1:
        success, message = converter.convert_epub(epub_files[0])
        if not success:
            sys.exit(1)
    else:
        results = converter.batch_convert(epub_files)

        successful = sum(1 for s, _ in results.values() if s)
        failed = len(results) - successful

        print(f"\nConversion Summary:")
        print(f"  Successful: {successful}")
        print(f"  Failed: {failed}")

        if failed > 0:
            sys.exit(1)


if __name__ == '__main__':
    main()