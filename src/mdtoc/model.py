"""Dataclasses describing headings, options, and refresh results."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True)
class Heading:
    """A single ATX heading discovered in a Markdown document."""

    level: int
    text: str
    line_no: int

    @property
    def slug(self) -> str:
        """GitHub-style anchor fragment for this heading."""
        chars = []
        for ch in self.text.lower():
            if ch.isalnum():
                chars.append(ch)
            elif ch in ' -_':
                chars.append('-')
        slug = ''.join(chars).strip('-')
        while '--' in slug:
            slug = slug.replace('--', '-')
        return slug or 'section'


@dataclass(frozen=True)
class TocOptions:
    """Marker and level configuration for one refresh run."""

    start_marker: str = '<!-- toc -->'
    end_marker: str = '<!-- tocstop -->'
    min_level: int = 2
    max_level: int = 3
    indent: str = '  '

    def accepts(self, level: int) -> bool:
        return self.min_level <= level <= self.max_level

    def validate(self) -> None:
        if self.min_level < 1 or self.max_level > 6:
            raise ValueError('heading levels must stay within 1..6')
        if self.min_level > self.max_level:
            raise ValueError('min level cannot exceed max level')
        if not self.start_marker or not self.end_marker:
            raise ValueError('markers must be non-empty')
        if self.start_marker == self.end_marker:
            raise ValueError('markers must differ')


@dataclass
class TocResult:
    """Outcome of refreshing one file."""

    path: str
    changed: bool
    headings: list[Heading] = field(default_factory=list)
    block: str = ''
