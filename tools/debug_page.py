"""Check one photo of a filled-in template, step by step.

    python tools/debug_page.py my_samples/page1.jpg

Prints what the reader sees and saves debug_rectified.png and debug_normalised.png in the
current folder. It runs the same steps as Writer.from_samples, including the contrast stretch.
"""

import sys

import cv2
import numpy as np

from penmimic import glyphs as G, template as T


def main(argv):
    if len(argv) != 2:
        print("usage: python tools/debug_page.py PHOTO", file=sys.stderr)
        return 2
    gray = cv2.imread(argv[1], cv2.IMREAD_GRAYSCALE)
    if gray is None:
        print(f"could not read image: {argv[1]}", file=sys.stderr)
        return 1
    print("image size:", gray.shape[::-1])
    try:
        rect = G.rectify(gray)
    except ValueError as error:
        print("rectify failed:", error, file=sys.stderr)
        return 1
    blackness = G.marker_blackness(rect)
    norm = G.stretch_contrast(G.normalise_lighting(rect), blackness)   # same as the real pipeline
    cv2.imwrite("debug_rectified.png", rect)
    cv2.imwrite("debug_normalised.png", norm)
    print(f"corner square blackness: {blackness:.0f} (0 = perfect black, higher = washed out)")
    print("page number read:", G.read_page_number(norm), f"(should be 1-{T.PAGE_COUNT})")
    print("template style:", G.detect_template_style(norm))

    x0, y0, _, _ = T.cell_box(0, 0)
    x1, y1 = T.cell_box(T.ROWS_PER_PAGE - 1, T.VARIANTS - 1)[2:]
    grid = norm[y0:y1, x0:x1]
    print("darkest 0.5% of grid pixels:", int(np.percentile(grid, 0.5)),
          f"(real ink should be well under {G.INK_THRESHOLD})")
    print(f"pixels under {G.INK_THRESHOLD}:", int((grid < G.INK_THRESHOLD).sum()),
          "| under 190:", int((grid < 190).sum()))
    print("saved debug_rectified.png and debug_normalised.png")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
