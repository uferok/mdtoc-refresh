"""Command line entry point for the mdtoc refresher."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import refresh_file
from .model import TocOptions


def build_parser():
    parser = argparse.ArgumentParser(
        prog='mdtoc',
        description='Insert or refresh a Markdown table of contents between marker comments.',
    )
    parser.add_argument('files', nargs='+', type=Path, help='Markdown files to process')
    parser.add_argument('--check', action='store_true', help='exit 1 when a file is stale')
    parser.add_argument('--min-level', type=int, default=2, help='lowest heading level included')
    parser.add_argument('--max-level', type=int, default=3, help='highest heading level included')
    parser.add_argument('--start-marker', default='<!-- toc -->')
    parser.add_argument('--end-marker', default='<!-- tocstop -->')
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    options = TocOptions(
        start_marker=args.start_marker,
        end_marker=args.end_marker,
        min_level=args.min_level,
        max_level=args.max_level,
    )
    try:
        options.validate()
    except ValueError as exc:
        parser.error(str(exc))

    stale = 0
    for path in args.files:
        try:
            result = refresh_file(path, options, write=not args.check)
        except (OSError, ValueError) as exc:
            print(f'{path}: {exc}', file=sys.stderr)
            stale += 1
            continue
        state = 'stale' if result.changed else 'ok'
        print(f'{path}: {state} ({len(result.headings)} headings)')
        if result.changed:
            stale += 1
    if args.check and stale:
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
