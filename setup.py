#!/usr/bin/env python3
from setuptools import setup, find_packages
from pathlib import Path

# Read README file
this_directory = Path(__file__).parent
long_description = (this_directory / "README.md").read_text(encoding='utf-8')

# Read requirements
requirements = []
requirements_file = this_directory / "requirements.txt"
if requirements_file.exists():
    requirements = requirements_file.read_text().strip().split('\n')
    requirements = [req.strip() for req in requirements if req.strip() and not req.startswith('#')]

setup(
    name="epub2md",
    version="1.0.0",
    author="epub2md",
    author_email="",
    description="Convert EPUB ebooks to Markdown format with preserved structure",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/your-username/epub_to_md",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: End Users/Desktop",
        "Topic :: Text Processing :: Markup",
        "Topic :: Utilities",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
    ],
    python_requires=">=3.8",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "epub2md=epub2md.cli:main",
        ],
    },
    keywords="epub markdown converter ebook",
    project_urls={
        "Bug Reports": "https://github.com/your-username/epub_to_md/issues",
        "Source": "https://github.com/your-username/epub_to_md",
    },
)