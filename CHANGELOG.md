# Changelog

## Unreleased
### Fixed
- Photos taken on a desk darker than the paper failed with "Could not find the 4 black corner squares".
  The page is now found on any plain desk, from black to white, and a dark object beside it is ignored.

## 0.1.3
Same code as 0.1.2, released with the fixed README under a regular version number.
- The README installs with `pip install PenMimic` and links to https://pypi.org/project/PenMimic/.
- Removed the Tests badge, which showed as a broken image on PyPI.
- Links in the README now work on the PyPI page too (they point to the files on GitHub).

## 0.1.2.post1
Documentation-only post-release of 0.1.2 with the README changes listed under 0.1.3.

## 0.1.2

### Fixed
- `Writer.from_glyphs()` always made a block writer, so cursive letters loaded this way were not joined.
  It now reads the style from the folder (`glyphs_cursive`, or the saved `source.json`), or takes `style=`.
- Templates generated on Windows or macOS used Pillow's tiny bitmap font, because only Linux font paths were tried.
  Windows and macOS fonts are now tried too, with Pillow's built-in scalable font as the last fallback.
- `…` (ellipsis) was written as a single `.`; it is now written as `...`.
- Non-breaking spaces (common in text copied from web pages) were dropped, joining two words into one.
  They are now treated as normal spaces. Windows line endings (`\r\n`) are handled too.
- `tools/debug_page.py` skipped the contrast-stretch step, so it did not show what the reader really sees.
  It now runs the same steps as `from_samples`, reports the page style and gives clear errors.

### Added
- Saved letters are reused: `Writer.from_samples()` only reads the photos again if one was added, removed or changed.
  Use `refresh=True` (or `--refresh` on the command line) to force a fresh read.
- Tests for each fix (50 tests in total).
- CI now also runs on Python 3.14, Windows and macOS.

## 0.1.1
- Block and cursive templates, PNG and GIF output, command line and Flask demo.
