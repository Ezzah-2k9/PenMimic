"""The page must be found on any desk, not only on a white one."""

import cv2
import numpy as np
import pytest

from helpers import fill_page, photograph
from penmimic import glyphs as G


@pytest.fixture(scope="module")
def filled_page():
    return fill_page(1)


@pytest.mark.parametrize("desk", [20, 80, 130, 160, 180, 200, 225, 250])
def test_corner_squares_are_found_on_any_desk(filled_page, desk):
    expected = G.find_marker_centers(photograph(filled_page, desk=255))
    found = G.find_marker_centers(photograph(filled_page, desk=desk))
    assert np.abs(found - expected).max() < 3


def test_letters_are_read_from_a_page_on_a_grey_desk(filled_page, tmp_path):
    path = tmp_path / "page.png"
    cv2.imwrite(str(path), photograph(filled_page, desk=130))
    by_char = G.extract_from_photos([path])
    assert len(by_char) == 15 and all(len(v) == 5 for v in by_char.values())


def test_a_dark_object_next_to_the_page_is_ignored(filled_page):
    photo = photograph(filled_page, desk=235)
    expected = G.find_marker_centers(photo)
    photo = cv2.copyMakeBorder(photo, 0, 0, 0, 500, cv2.BORDER_CONSTANT, value=235)
    cv2.rectangle(photo, (1800, 900), (2100, 1250), 30, -1)      # e.g. a phone or a mug
    assert np.abs(G.find_marker_centers(photo) - expected).max() < 3
