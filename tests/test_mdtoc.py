"""Tests for heading extraction and TOC refresh behaviour."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from mdtoc.core import extract_headings, find_block, refresh_file, refresh_text
from mdtoc.model import Heading, TocOptions

SAMPLE = '''# Demo

Intro line.

<!-- toc -->
<!-- tocstop -->

## Install

Body.

## Usage

### Flags

More.
'''


class HeadingTests(unittest.TestCase):
    def test_levels_and_slugs(self):
        headings = extract_headings(SAMPLE, TocOptions())
        self.assertEqual([h.level for h in headings], [1, 2, 2, 3])
        self.assertEqual(headings[2].slug, 'usage')

    def test_fenced_blocks_are_skipped(self):
        text = '# Top\n\n```\n## not a heading\n```\n\n## Real\n'
        headings = extract_headings(text, TocOptions())
        self.assertEqual([h.text for h in headings], ['Top', 'Real'])

    def test_slug_collapses_repeats(self):
        heading = Heading(level=2, text='Dry  Run -- Now!', line_no=1)
        self.assertEqual(heading.slug, 'dry-run-now')


class RenderTests(unittest.TestCase):
    def test_nested_list_from_levels(self):
        options = TocOptions()
        _, _, block = refresh_text(SAMPLE, options)
        self.assertIn('- [Install](#install)', block)
        self.assertIn('  - [Flags](#flags)', block)
        self.assertNotIn('[Demo]', block)


class RefreshTests(unittest.TestCase):
    def test_refresh_is_idempotent(self):
        options = TocOptions()
        once, _, _ = refresh_text(SAMPLE, options)
        twice, _, _ = refresh_text(once, options)
        self.assertEqual(once, twice)

    def test_missing_markers_raise(self):
        with self.assertRaises(ValueError):
            refresh_text('# Title\n', TocOptions())

    def test_find_block_offsets(self):
        span = find_block(SAMPLE, TocOptions())
        self.assertIsNotNone(span)
        start, end = span
        self.assertEqual(SAMPLE[start:end].count('\n'), 1)


class FileTests(unittest.TestCase):
    def test_check_mode_does_not_write(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'README.md'
            path.write_text(SAMPLE, encoding='utf-8')
            result = refresh_file(path, TocOptions(), write=False)
            self.assertTrue(result.changed)
            self.assertEqual(path.read_text(encoding='utf-8'), SAMPLE)

    def test_write_mode_updates_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'README.md'
            path.write_text(SAMPLE, encoding='utf-8')
            refresh_file(path, TocOptions(), write=True)
            text = path.read_text(encoding='utf-8')
            self.assertIn('- [Usage](#usage)', text)
            again = refresh_file(path, TocOptions(), write=True)
            self.assertFalse(again.changed)


if __name__ == '__main__':
    unittest.main()
