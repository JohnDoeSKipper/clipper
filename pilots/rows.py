"""Every shot of a film as one row of ten stills, to find what goes wrong in the middle of it (an ear that breaks, a nose that grows).

    SET=seven python pilots/rows.py <channel> <folder with the film's pictures> <where to put them> [only these shots, with commas]

Writes <where>01.jpg, <where>02.jpg ... with six shots each, a little brighter than the film. Repair a shot in pilots/seven_cut.json.
"""
import math
import os
import sys

import cv2
import numpy as np

SET = os.environ.get("SET", "six")      # film_seven sets SET itself, so it is read first
STILLS, ROWS, SIZE = 10, 6, (198, 352)
fps = 30


def plan(channel):
    """(name, from, to) of every shot, and how many pictures a second the film has"""
    if SET == "six":
        import film_six
        return [(name, start, end) for name, _, start, end in film_six.plan(channel)[0]], 30
    import film_seven
    return [(name, start, end) for name, _, _, start, end, _ in film_seven.cuts(channel)], film_seven.fps(channel)


def row(folder, name, start, end):
    first, last = math.ceil(start * fps - 1e-6), math.ceil(end * fps - 1e-6) - 1
    stills = []
    for n in np.linspace(first, last, STILLS).round().astype(int):
        im = cv2.imread(f"{folder}/f_{n:05d}.jpg")
        im = cv2.resize(im, SIZE, interpolation=cv2.INTER_AREA).astype(np.float32)
        stills.append(np.clip(255 * (im / 255) ** .8, 0, 255).astype(np.uint8))
    out = np.hstack(stills)
    cv2.putText(out, name, (5, 20), 0, .6, (0, 255, 0), 2)
    return out


def main():
    global fps
    channel, folder, where = sys.argv[1:4]
    only = sys.argv[4].split(",") if len(sys.argv) > 4 else None
    shots, fps = plan(channel)
    rows = [row(folder, name, start, end) for name, start, end in shots if (not only or name in only) and os.path.exists(f"{folder}/f_{math.ceil(start * fps - 1e-6):05d}.jpg")]
    for k in range(0, len(rows), ROWS):
        cv2.imwrite(f"{where}{k // ROWS + 1:02d}.jpg", np.vstack(rows[k:k + ROWS]), [cv2.IMWRITE_JPEG_QUALITY, 88])
    print(len(rows), "shots,", math.ceil(len(rows) / ROWS), "pictures")


if __name__ == "__main__":
    main()
