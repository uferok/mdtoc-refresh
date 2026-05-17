"""mdtoc: refresh a Markdown table of contents between marker comments."""

from .core import extract_headings, refresh_file, refresh_text, render_toc
from .model import Heading, TocOptions, TocResult

__all__ = [
    'Heading',
    'TocOptions',
    'TocResult',
    'extract_headings',
    'refresh_file',
    'refresh_text',
    'render_toc',
]

__version__ = '0.1.0'
