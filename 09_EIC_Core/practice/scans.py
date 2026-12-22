"""How often a worn picture of a request is read right, asked about, or quietly read wrong. Development figures only.

    python3 practice/scans.py 0 20        draws requests number 0 to 19, each with its own size, tilt, blur, shadow and noise
"""
from collections import Counter
import io
from pathlib import Path
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

sys.path.insert(0, str(Path(__file__).parents[1]))
from eic.intake import files, passages                                   # noqa: E402
from eic.intake.understand import ADOPTED, Source, core, understand      # noqa: E402

RULES = ["Each clerk records whether it is using each printer.", "At the start, nothing is recorded.", "A clerk may start using a printer.",
         "A clerk may stop using a printer.", "At most one clerk may use a printer at a time."]


def worn(lines, seed):
    r = random.Random(seed)
    size = r.choice([18, 22, 26, 32])
    font, im = ImageFont.load_default(size), Image.new("L", (size * 32, size * 2 * len(lines) + 80), 255)
    draw = ImageDraw.Draw(im)
    for i, line in enumerate(lines):
        draw.text((40, 40 + i * size * 2), line, font=font, fill=r.choice([10, 60, 110]))
    tilt, blur, noise = r.uniform(-5, 5), r.choice([0, .6, 1.0, 1.4]), r.choice([0, 8, 20])
    im = im.rotate(tilt, expand=True, fillcolor=255, resample=Image.BICUBIC).filter(ImageFilter.GaussianBlur(blur))
    a = np.asarray(im, float) * np.linspace(1, r.uniform(.5, 1), im.width)[None, :] + np.random.default_rng(seed).normal(0, noise, (im.height, im.width))
    out = io.BytesIO()
    Image.fromarray(a.clip(0, 255).astype("uint8")).save(out, "JPEG", quality=r.choice([40, 80]))
    return out.getvalue(), dict(size=size, tilt=round(tilt, 1), blur=blur, noise=noise)


def said(name, data):
    read = files.read(files.File(name, data, adopted=True))
    found, problems = passages.of(read)
    return understand([Source(name, ADOPTED, found, [*read.get("unsupported", ()), *problems], origin=name, refused=read.get("refused"))])


def main(first, last):
    count = Counter()
    for seed in range(first, last):
        r = random.Random(1000 + seed)
        lines = [f"There are {r.randint(1, 9)} printers and {r.randint(1, 9)} clerks.", *RULES]
        true, (data, how) = said("r.txt", "\n".join(lines).encode()), worn(lines, seed)
        got = said("r.jpg", data)
        end = ("right" if core(got.description) == core(true.description) else "QUIETLY WRONG") if got.supported else "open, and said so"
        count[end] += 1
        print(seed, how, end, flush=True)
    print(dict(count))


if __name__ == "__main__":
    main(int(sys.argv[1]), int(sys.argv[2]))
