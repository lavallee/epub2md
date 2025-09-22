#!/usr/bin/env python3
import argparse
import json
import logging
import os
import re
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.parse import unquote

import ebooklib
from ebooklib import epub
import html2text
from bs4 import BeautifulSoup
from PIL import Image


logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class EPUBToMarkdownConverter:
    def __init__(self, output_base_dir: str = "output", single_file: bool = False, 
                 preserve_structure: bool = True):
        self.output_base_dir = Path(output_base_dir)
        self.output_base_dir.mkdir(exist_ok=True)
        self.single_file = single_file
        self.preserve_structure = preserve_structure
        self.h2t = html2text.HTML2Text()
        self.h2t.ignore_links = False
        self.h2t.ignore_images = False
        self.h2t.body_width = 0
        self.h2t.single_line_break = True
        
    def sanitize_filename(self, filename: str, max_length: int = 100) -> str:
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        filename = re.sub(r'[\s\-]+', '_', filename)
        filename = re.sub(r'_+', '_', filename)
        filename = filename.strip('_').lower()
        
        if len(filename) > max_length:
            filename = filename[:max_length].rsplit('_', 1)[0]
        
        return filename or "untitled"
    
    def extract_metadata(self, book: epub.EpubBook) -> Dict:
        metadata = {
            'title': 'Unknown Title',
            'author': 'Unknown Author',
            'language': 'en',
            'publisher': None,
            'date': None,
            'description': None,
            'subjects': [],
            'identifiers': {}
        }
        
        try:
            title = book.get_metadata('DC', 'title')
            if title:
                metadata['title'] = title[0][0]
        except:
            pass
        
        try:
            creator = book.get_metadata('DC', 'creator')
            if creator:
                metadata['author'] = creator[0][0]
        except:
            pass
        
        try:
            lang = book.get_metadata('DC', 'language')
            if lang:
                metadata['language'] = lang[0][0]
        except:
            pass
        
        try:
            publisher = book.get_metadata('DC', 'publisher')
            if publisher:
                metadata['publisher'] = publisher[0][0]
        except:
            pass
        
        try:
            date = book.get_metadata('DC', 'date')
            if date:
                metadata['date'] = date[0][0]
        except:
            pass
        
        try:
            description = book.get_metadata('DC', 'description')
            if description:
                metadata['description'] = description[0][0]
        except:
            pass
        
        try:
            subjects = book.get_metadata('DC', 'subject')
            if subjects:
                metadata['subjects'] = [s[0] for s in subjects]
        except:
            pass
        
        try:
            identifiers = book.get_metadata('DC', 'identifier')
            if identifiers:
                for ident in identifiers:
                    id_type = ident[1].get('id', 'unknown')
                    metadata['identifiers'][id_type] = ident[0]
        except:
            pass
        
        return metadata
    
    def create_output_directory(self, epub_path: Path, metadata: Dict) -> Path:
        title_part = self.sanitize_filename(metadata['title'])[:50]
        author_part = self.sanitize_filename(metadata['author'])[:30]
        
        if title_part != 'unknown_title' and author_part != 'unknown_author':
            dir_name = f"{title_part}_{author_part}"
        elif title_part != 'unknown_title':
            dir_name = title_part
        else:
            file_stem = self.sanitize_filename(epub_path.stem)
            dir_name = file_stem
        
        output_dir = self.output_base_dir / dir_name
        
        counter = 1
        original_dir = output_dir
        while output_dir.exists():
            output_dir = Path(f"{original_dir}_{counter}")
            counter += 1
        
        output_dir.mkdir(parents=True, exist_ok=True)
        (output_dir / 'images').mkdir(exist_ok=True)
        if self.preserve_structure and not self.single_file:
            (output_dir / 'chapters').mkdir(exist_ok=True)
        
        logger.info(f"Created output directory: {output_dir}")
        return output_dir
    
    def save_image(self, book: epub.EpubBook, item: epub.EpubItem, output_dir: Path) -> str:
        try:
            image_name = Path(item.get_name()).name
            if not image_name:
                image_name = f"image_{item.id}.{item.media_type.split('/')[-1]}"
            
            image_name = self.sanitize_filename(image_name, max_length=255)
            image_path = output_dir / 'images' / image_name
            
            image_content = item.get_content()
            with open(image_path, 'wb') as f:
                f.write(image_content)
            
            logger.debug(f"Saved image: {image_path}")
            return f"images/{image_name}"
        except Exception as e:
            logger.warning(f"Failed to save image {item.id}: {str(e)}")
            return None
    
    def process_html_content(self, content: str, book: epub.EpubBook, output_dir: Path) -> str:
        soup = BeautifulSoup(content, 'lxml')
        
        for img in soup.find_all('img'):
            src = img.get('src', '')
            if src:
                src = unquote(src)
                src = src.lstrip('../')
                
                for item in book.get_items():
                    if item.get_type() == ebooklib.ITEM_IMAGE:
                        item_name = item.get_name()
                        if src in item_name or item_name.endswith(src):
                            relative_path = self.save_image(book, item, output_dir)
                            if relative_path:
                                img['src'] = relative_path
                            break
        
        html_content = str(soup)
        markdown_content = self.h2t.handle(html_content)
        
        markdown_content = re.sub(r'\n{3,}', '\n\n', markdown_content)
        markdown_content = markdown_content.strip()
        
        return markdown_content
    
    def get_chapter_title(self, item: epub.EpubItem, chapter_num: int) -> str:
        try:
            soup = BeautifulSoup(item.get_content(), 'lxml')
            
            for tag in ['h1', 'h2', 'h3', 'title']:
                heading = soup.find(tag)
                if heading and heading.text.strip():
                    title = heading.text.strip()
                    title = re.sub(r'\s+', ' ', title)
                    return self.sanitize_filename(title, max_length=50)
            
            if item.get_name():
                name = Path(item.get_name()).stem
                if name and name.lower() not in ['index', 'toc', 'nav']:
                    return self.sanitize_filename(name, max_length=50)
        except:
            pass
        
        return f"chapter_{chapter_num:02d}"
    
    def convert_epub(self, epub_path: str) -> Tuple[bool, str]:
        epub_path = Path(epub_path)
        
        if not epub_path.exists():
            return False, f"File not found: {epub_path}"
        
        if not epub_path.suffix.lower() == '.epub':
            return False, f"Not an EPUB file: {epub_path}"
        
        try:
            logger.info(f"Processing: {epub_path}")
            
            book = epub.read_epub(str(epub_path))
            
            metadata = self.extract_metadata(book)
            output_dir = self.create_output_directory(epub_path, metadata)
            
            with open(output_dir / 'metadata.json', 'w', encoding='utf-8') as f:
                json.dump(metadata, f, indent=2, ensure_ascii=False)
            
            chapters = []
            chapter_contents = []
            
            for i, item in enumerate(book.get_items_of_type(ebooklib.ITEM_DOCUMENT)):
                try:
                    logger.info(f"Processing chapter {i+1}")
                    
                    content = item.get_content().decode('utf-8', errors='ignore')
                    markdown_content = self.process_html_content(content, book, output_dir)
                    
                    if not markdown_content.strip():
                        continue
                    
                    chapter_title = self.get_chapter_title(item, len(chapters) + 1)
                    chapters.append(chapter_title)
                    
                    if self.single_file:
                        chapter_contents.append(f"# {chapter_title}\n\n{markdown_content}")
                    else:
                        chapter_file = output_dir / 'chapters' / f"{len(chapters):02d}_{chapter_title}.md"
                        with open(chapter_file, 'w', encoding='utf-8') as f:
                            f.write(f"# {chapter_title}\n\n{markdown_content}")
                        logger.info(f"Saved chapter: {chapter_file.name}")
                    
                except Exception as e:
                    logger.error(f"Error processing chapter {i+1}: {str(e)}")
                    continue
            
            if self.single_file and chapter_contents:
                full_book_path = output_dir / 'full_book.md'
                with open(full_book_path, 'w', encoding='utf-8') as f:
                    book_header = f"# {metadata['title']}\n\n"
                    book_header += f"**Author:** {metadata['author']}\n\n"
                    if metadata.get('description'):
                        book_header += f"**Description:** {metadata['description']}\n\n"
                    book_header += "---\n\n"
                    
                    f.write(book_header)
                    f.write("\n\n---\n\n".join(chapter_contents))
                
                logger.info(f"Saved complete book to: {full_book_path}")
            
            toc_content = f"# {metadata['title']}\n\n"
            toc_content += f"**Author:** {metadata['author']}\n\n"
            if metadata.get('description'):
                toc_content += f"**Description:** {metadata['description']}\n\n"
            
            toc_content += "## Table of Contents\n\n"
            for i, chapter in enumerate(chapters, 1):
                if self.single_file:
                    toc_content += f"{i}. {chapter}\n"
                else:
                    toc_content += f"{i}. [{chapter}](chapters/{i:02d}_{chapter}.md)\n"
            
            with open(output_dir / 'README.md', 'w', encoding='utf-8') as f:
                f.write(toc_content)
            
            logger.info(f"Conversion complete! Output saved to: {output_dir}")
            return True, str(output_dir)
            
        except Exception as e:
            error_msg = f"Error converting {epub_path}: {str(e)}"
            logger.error(error_msg)
            return False, error_msg
    
    def batch_convert(self, epub_files: List[str]) -> Dict[str, Tuple[bool, str]]:
        results = {}
        
        for epub_file in epub_files:
            success, message = self.convert_epub(epub_file)
            results[epub_file] = (success, message)
            
            if success:
                logger.info(f"✓ {epub_file} -> {message}")
            else:
                logger.error(f"✗ {epub_file}: {message}")
        
        return results


def main():
    parser = argparse.ArgumentParser(
        description='Convert EPUB files to Markdown format',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''Examples:
  %(prog)s book.epub                    # Convert single EPUB
  %(prog)s book1.epub book2.epub        # Convert multiple EPUBs
  %(prog)s *.epub                       # Convert all EPUBs in directory
  %(prog)s book.epub --single-file      # Save as single markdown file
  %(prog)s book.epub --output-dir books # Custom output directory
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
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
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