# mdtoc-refresh

Keeps a Markdown table of contents honest. The TOC lives between two marker
comments, so the rest of the file stays hand-written.

## Quick start

```sh
python -m mdtoc README.md --check
python -m mdtoc README.md
```

`--check` writes nothing and exits non-zero when a block is stale, which is
what you want in CI.

## Markers

```md
<!-- toc -->
<!-- tocstop -->
```

Both markers must exist exactly once. Missing markers are reported per file
and counted as failures.

## Flags

| Flag | Default | Meaning |
| --- | --- | --- |
| `--check` | off | dry run, exit 1 when stale |
| `--min-level` | `2` | lowest heading level included |
| `--max-level` | `3` | highest heading level included |
| `--start-marker` | `<!-- toc -->` | opening marker |
| `--end-marker` | `<!-- tocstop -->` | closing marker |

Exit codes: `0` clean, `1` stale or unreadable file, `2` bad flag values.

## Sample run

Input section:

```md
<!-- toc -->
<!-- tocstop -->

## Install
### From source
```

After `python -m mdtoc notes.md`:

```md
<!-- toc -->
- [Install](#install)
  - [From source](#from-source)
<!-- tocstop -->

## Install
### From source
```

Headings inside fenced code blocks are ignored. Slugs are lowercased,
punctuation is dropped, spaces and underscores become dashes.

## Tests

```sh
python -m unittest discover -s tests
```
