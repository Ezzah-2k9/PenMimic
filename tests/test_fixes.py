"""Tests for the 0.1.2 fixes: glyph caching, from_glyphs style, ellipsis/spaces, template font, debug tool."""

import random
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageFont

from penmimic import Writer
from penmimic import glyphs as G
from penmimic import template as T
from penmimic.glyphs import Glyph
from penmimic.layout import LayoutOptions, layout_text

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture()
def own_samples(samples_dir, tmp_path):
    """A private copy of the fake photos, so cache tests do not disturb other tests."""
    folder = tmp_path / "samples"
    folder.mkdir()
    for photo in samples_dir.glob("*.jpg"):
        shutil.copy2(photo, folder / photo.name)
    return folder


def test_second_load_reuses_saved_glyphs(own_samples, monkeypatch):
    first = Writer.from_samples(own_samples)
    assert (own_samples / "glyphs_block" / "source.json").exists()

    def must_not_run(*args, **kwargs):
        raise AssertionError("photos were read again although they did not change")

    monkeypatch.setattr(G, "extract_from_photos", must_not_run)
    second = Writer.from_samples(own_samples)
    assert first.write("Same page", seed=5).image.tobytes() == second.write("Same page", seed=5).image.tobytes()


def test_refresh_or_changed_photo_reads_photos_again(own_samples, monkeypatch):
    Writer.from_samples(own_samples)
    calls = []
    real = G.extract_from_photos
    monkeypatch.setattr(G, "extract_from_photos", lambda *a, **k: calls.append(1) or real(*a, **k))

    Writer.from_samples(own_samples, refresh=True)
    assert len(calls) == 1

    photo = next(own_samples.glob("*.jpg"))
    Image.open(photo).save(photo, quality=80)          # the photo changed on disk
    Writer.from_samples(own_samples)
    assert len(calls) == 2


def test_from_glyphs_keeps_cursive_style(tmp_path):
    glyphs = {c: [Glyph(c, 0, Image.new("L", (40, 60), 255), 50, 10, 10)] for c in "ab"}
    folder = G.save_glyphs(glyphs, tmp_path / "glyphs_cursive")
    assert Writer.from_glyphs(folder).style == "cursive"
    assert Writer.from_glyphs(folder, style="block").style == "block"
    assert Writer.from_glyphs(G.save_glyphs(glyphs, tmp_path / "plain")).style == "block"


def test_ellipsis_becomes_three_dots_and_nbsp_is_a_space():
    glyphs = {c: [Glyph(c, 0, Image.new("L", (40, 60), 255), 50)] for c in "ab."}
    lay = layout_text("a…", glyphs, LayoutOptions(jitter=0), random.Random(1))
    assert [p.glyph.char for p in lay.placements] == ["a", ".", ".", "."]

    joined = layout_text("ab", glyphs, LayoutOptions(jitter=0), random.Random(1))
    spaced = layout_text("a b", glyphs, LayoutOptions(jitter=0), random.Random(1))
    assert len(spaced.placements) == 2                  # the space was not silently dropped
    assert spaced.placements[1].x > joined.placements[1].x


def test_template_font_is_full_size_on_every_os():
    for bold in (False, True):
        font = T._font(76, bold)
        assert isinstance(font, ImageFont.FreeTypeFont)
        top, bottom = font.getbbox("A")[1], font.getbbox("A")[3]
        assert bottom - top > 40                         # the old fallback drew ~11 px letters


def test_debug_tool_runs_on_a_photo(samples_dir, tmp_path):
    photo = sorted(samples_dir.glob("*.jpg"))[0]
    result = subprocess.run([sys.executable, str(ROOT / "tools" / "debug_page.py"), str(photo)],
                            cwd=tmp_path, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    assert "page number read: 1" in result.stdout
    assert (tmp_path / "debug_normalised.png").exists()
