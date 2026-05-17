"""Extract headings and rebuild the table of contents block."""

from __future__ import annotations

from pathlib import Path

from .model import Heading, TocOptions, TocResult


def _code_mask(lines):
    """Yield (line, inside_fence) pairs, toggling on fence markers."""
    inside = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith('```') or stripped.startswith('~~~'):
            inside = not inside
            yield line, True
            continue
        yield line, inside


def extract_headings(text, options):
    """Collect ATX headings that fall outside fenced code blocks."""
    headings = []
    for line_no, (line, inside) in enumerate(_code_mask(text.splitlines()), start=1):
        if inside:
            continue
        stripped = line.strip()
        if not stripped.startswith('#'):
            continue
        level = len(stripped) - len(stripped.lstrip('#'))
        if level < 1 or level > 6:
            continue
        body = stripped[level:].strip()
        if not body:
            continue
        headings.append(Heading(level=level, text=body, line_no=line_no))
    return headings


def render_toc(headings, options):
    """Render nested Markdown list items for the accepted headings."""
    rows = []
    for heading in headings:
        if not options.accepts(heading.level):
            continue
        depth = heading.level - options.min_level
        rows.append(f'{options.indent * depth}- [{heading.text}](#{heading.slug})')
    return '\n'.join(rows)


def find_block(text, options):
    """Return (start, end) offsets of the marker block, or None."""
    start = text.find(options.start_marker)
    if start == -1:
        return None
    end = text.find(options.end_marker, start + len(options.start_marker))
    if end == -1:
        return None
    return start, end + len(options.end_marker)


def refresh_text(text, options):
    """Return updated text, headings, and the rendered block."""
    options.validate()
    span = find_block(text, options)
    if span is None:
        raise ValueError('marker comments not found')
    start, end = span
    headings = extract_headings(text, options)
    body = render_toc(headings, options)
    if body:
        block = f'{options.start_marker}\n{body}\n{options.end_marker}'
    else:
        block = f'{options.start_marker}\n{options.end_marker}'
    updated = text[:start] + block + text[end:]
    return updated, headings, block


def refresh_file(path, options, write=False):
    """Refresh one file on disk, optionally persisting the result."""
    target = Path(path)
    original = target.read_text(encoding='utf-8')
    updated, headings, block = refresh_text(original, options)
    changed = updated != original
    if write and changed:
        target.write_text(updated, encoding='utf-8')
    return TocResult(path=str(target), changed=changed, headings=headings, block=block)
