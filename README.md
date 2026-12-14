# PenMimic

[![PyPI](https://img.shields.io/pypi/v/PenMimic)](https://pypi.org/project/PenMimic/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](https://github.com/Ezzah-2k9/PenMimic/blob/main/LICENSE)

Write any text in **your own handwriting** from Python. Fill in a printable template, photograph it, and
`penmimic` cuts out your letters and uses them to write whatever you like, as a PNG or an animated GIF.

## The problem
Typed text feels impersonal. Existing handwriting tools are closed, limited, or hard to use from code.

## The solution
A small library with a short API:

```python
from penmimic import Writer

w = Writer.from_samples("my_samples/")
w.write("Hello world").save("note.png")
w.write("Hello world").animate("note.gif")
```

Each letter is picked at random from five of your own versions, then given a tiny random change in size,
tilt, height and spacing, so the page does not look copy-pasted.

## Install

Python 3.10 or newer.

```bash
pip install PenMimic
```

To get the very latest code from GitHub instead: `pip install git+https://github.com/Ezzah-2k9/PenMimic.git`.
See the [changelog](https://github.com/Ezzah-2k9/PenMimic/blob/main/CHANGELOG.md) for what changed in each version.

The web demo is not part of the installed package; to run it, clone the repository (see **Demo website** below).

## Use it

**1. Get and print the template(s)** (5 A4 pages each). There are two: **block** letters and **cursive**.

Download the ready-made PDFs:
- [Block letters template (PDF)](https://github.com/Ezzah-2k9/PenMimic/raw/main/templates/penmimic_block_template.pdf)
- [Cursive template (PDF)](https://github.com/Ezzah-2k9/PenMimic/raw/main/templates/penmimic_cursive_template.pdf)

Or generate them yourself after installing:
```bash
penmimic --make-templates templates/                 # makes both PDFs
penmimic --make-template block.pdf                   # just block
penmimic --make-template cursive.pdf --style cursive # just cursive
```
In the cursive sheet, every a-z box has a dotted baseline, an x-height line, a filled dot (start) and a hollow
dot (end). Write one natural letter with a short lead-in at the filled dot and a short flick at the hollow dot.
You do not have to fill in both sheets: fill the style(s) you want. Photos of both can sit in the same folder.

**2. Fill it in** with a dark pen. Write every character in every box, sitting on the dotted line.

**3. Photograph each page.** Whole page in view, flat, good light, plain surface, held upright (portrait).
Put the photos in a folder, e.g. `my_samples/`. File names do not matter: each page is recognised from the
small squares in its header.

**4. Write.**
```python
from penmimic import Writer
w = Writer.from_samples("my_samples/", style="cursive")   # or "block" (default); letters saved in my_samples/glyphs_cursive/
w.write("Dear diary,\nToday was good.", size=1.2, ink="navy", paper="lined",
        line_spacing=1.8, jitter=0.8, seed=42).save("diary.png")
```

The first run reads your photos and saves the cut-out letters in `my_samples/glyphs_<style>/`. Later runs reuse
those saved letters, so they start instantly, unless you add, remove or replace a photo. To force a fresh read
(for example after upgrading penmimic), pass `refresh=True` or `--refresh` on the command line.

Already have a folder of saved letters (one with `glyphs.json` in it)? Load it directly:
```python
w = Writer.from_glyphs("my_samples/glyphs_cursive")   # style is detected from the folder
```

Command line:
```bash
penmimic "Hello world" --samples my_samples --style cursive -o note.png
penmimic "Hello world" --samples my_samples -o note.gif --paper lined --ink navy
penmimic "Hello world" --samples my_samples --refresh -o note.png   # re-read the photos
```
Run `penmimic --help` to see every option.

### Options for `write()`
| Option | Default | Meaning |
|---|---|---|
| `letter_spacing` | 1.0 | 0-3. Gap between letters (in cursive, above 1 opens the joins) |
| `word_spacing` | 1.0 | 0-3. Gap between words |
| `size` | 1.0 | Text size (1.0 = as written on the template) |
| `ink` | `#1b1b3a` | Ink colour: name or hex |
| `line_spacing` | 1.6 | Gap between lines, as a multiple of a typical letter height |
| `jitter` | 1.0 | 0 = identical letters, 1 = natural, 2 = messy (max) |
| `paper` | `plain` | `plain` or `lined` |
| `width` / `margin` | 1600 / 80 | Page size in pixels |
| `seed` | None | Same seed = same result every time |

Typographic characters pasted from Word or a web page are handled: curly quotes become straight quotes,
dashes become `-`, `…` becomes `...`, and non-breaking spaces become normal spaces.

## Demo website
From a clone of this repository (see **Development** below for how to clone it and make a virtual environment):
```bash
pip install -e ".[demo]"
export PENMIMIC_SAMPLES=my_samples     # Windows PowerShell: $env:PENMIMIC_SAMPLES="my_samples"
python demo/app.py                     # open http://127.0.0.1:5000
```

## If a photo is not read properly
From a clone of this repository, run the debug tool on that one photo. It prints what the reader sees (page number, style, how dark the ink is)
and saves `debug_rectified.png` and `debug_normalised.png` so you can look at the flattened page:
```bash
python tools/debug_page.py my_samples/page3.jpg
```

## Development
```bash
git clone https://github.com/Ezzah-2k9/PenMimic.git
cd PenMimic
python -m venv .venv                  # Windows: .venv\Scripts\activate   macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
pytest
```
See [HOW_IT_WORKS.md](https://github.com/Ezzah-2k9/PenMimic/blob/main/HOW_IT_WORKS.md) for a tour of the code and
[CHANGELOG.md](https://github.com/Ezzah-2k9/PenMimic/blob/main/CHANGELOG.md) for what changed.

## Results
- 50 automated tests (`pytest`), run by GitHub Actions on Python 3.10 to 3.14 and on Windows and macOS.
- The tests use *synthetic* "handwriting" made from a computer font, photographed with simulated perspective,
  shadow and noise. They prove the pipeline works, not that it looks good on every real hand.

## Limitations
- Needs a clean template: a pen that is too light, boxes crossed by ink, or a dark/uneven background can break extraction.
- Cursive mode overlaps and tightens letters inside a word so they touch, but it still pastes separate letter images; it does not draw one continuous pen stroke.
- Only the characters on the template (A-Z, a-z, 0-9, `.,!?'"-:;()`). Others fall back to the other case,
  then `?`, then a blank gap.
- Photos must show the whole page, roughly upright. Very strong shadows or extreme angles fail with a clear error.
- It copies your letters; it does not learn how you write. A neural stroke model is planned for version 0.2.
- Left-to-right scripts only.

## Credits
- Built by Ezzah Najmal.
- Libraries: OpenCV, Pillow, NumPy, Flask, pytest.

## Licence
MIT. See [LICENSE](https://github.com/Ezzah-2k9/PenMimic/blob/main/LICENSE). Handwriting samples are personal data: only use your own or ones you have permission to use.
