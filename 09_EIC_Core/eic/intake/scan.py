"""Read a scanned or photographed page. Runs inside the limited process (worker.py) only.

The characters are read by Tesseract, a separate third-party program with a pretrained English model. It is not part of
EIC, and every result says which version and model read it. The page is read three times, from three differently cleaned
pictures. Where the readings differ, or the program itself was unsure, every reading is kept: this file never picks one
silently. Places are given in the pixels of the picture as sent, after the camera's own turn mark is followed.
"""
import hashlib
import html
import io
import os
from pathlib import Path
import re
import shutil
import subprocess

from reading import Refused, item

MOST_PIXELS, MOST_PAGES = 40_000_000, 5
UNSURE = 80.0          # of 100, what the program says of a word; below this it is marked as unsure
GOOD = 75.0            # words averaging this are the right way up
FAINT = 45.0           # a line below this on average is not text the program can read
OFFERED = 5.0          # another reading of one character is kept from here up
WIDE = 1.6             # a gap of this many letter heights starts a new column
FORMATS = ("PNG", "JPEG", "TIFF")


def tools():
    """What is needed and here, or the reason it cannot be used."""
    try:
        import numpy                     # noqa: F401
        from PIL import Image            # noqa: F401
    except ImportError as e:
        raise Refused(f"unsupported: pictures need the {e.name} package, which is not here") from None
    path = shutil.which("tesseract", path="/usr/bin:/usr/local/bin:/opt/homebrew/bin")
    if not path:
        raise Refused("unsupported: no program that reads characters from pictures (tesseract) is installed")
    return path


def about(path):
    said = subprocess.run([path, "--list-langs"], capture_output=True, text=True, timeout=10).stdout
    folder = re.search(r'"(.+?)"', said)
    if "eng" not in said.split() or not folder:
        raise Refused("unsupported: the reading program has no English model")
    model = Path(folder[1]) / "eng.traineddata"
    version = subprocess.run([path, "--version"], capture_output=True, text=True, timeout=10).stdout.split("\n")[0]
    return dict(program=version, model="eng", model_sha256=hashlib.sha256(model.read_bytes()).hexdigest(), part_of_eic=False)


def run(path, image, *options, model="eng"):
    out = io.BytesIO()
    image.save(out, "PNG")
    ran = subprocess.run([path, "stdin", "stdout", "-l", model, "--dpi", "300", *options], input=out.getvalue(), capture_output=True, timeout=50,
                         env=dict(OMP_THREAD_LIMIT="1", PATH=os.environ.get("PATH", ""), LC_ALL="C.UTF-8"))
    return ran.stdout.decode("utf-8", "replace") if ran.returncode == 0 else ""


# ---- getting the page straight and even

def even(gray):
    """Take out shadows: every point against the paper around it."""
    import numpy as np
    from PIL import Image, ImageFilter
    small = gray.resize((max(1, gray.width // 8), max(1, gray.height // 8)))
    paper = small.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(6)).resize(gray.size, Image.BILINEAR)
    a = np.asarray(gray, dtype=np.float32) / np.maximum(np.asarray(paper, dtype=np.float32), 1.0) * 255
    return Image.fromarray(a.clip(0, 255).astype("uint8"))


def tilt(gray):
    """The small angle at which the lines of text lie flattest."""
    import numpy as np
    from PIL import Image
    s = gray.resize((800, max(1, gray.height * 800 // gray.width)), Image.BILINEAR)
    def flat(angle):
        rows = (np.asarray(s.rotate(angle, fillcolor=255), dtype=np.float32) < 140).sum(axis=1).astype(float)
        return ((rows[1:] - rows[:-1]) ** 2).sum()
    rough = max((x * 1.0 for x in range(-8, 9)), key=flat)
    best = max((rough + x * 0.2 for x in range(-5, 6)), key=flat)
    return best if flat(best) > 1.05 * flat(0.0) else 0.0


def unruled(gray):
    """Rub out the long straight lines of a drawn table, which are read as letters otherwise."""
    import numpy as np
    from PIL import Image
    a = np.asarray(gray).copy()
    dark = a < 150
    for turned in (False, True):
        d = dark.T if turned else dark
        long = max(60, d.shape[1] // 12)
        if d.shape[1] <= long:
            continue
        total = np.concatenate([np.zeros((d.shape[0], 1), np.int32), np.cumsum(d, axis=1, dtype=np.int32)], axis=1)
        full = total[:, long:] - total[:, :-long] >= long          # a whole run of dark points begins here
        mark = np.zeros((d.shape[0], d.shape[1] + 1), np.int32)
        mark[:, :full.shape[1]] += full
        mark[:, long:long + full.shape[1]] -= full
        run_ = np.cumsum(mark, axis=1)[:, :-1] > 0
        run_[1:] |= run_[:-1].copy()
        run_[:-1] |= run_[1:].copy()
        a[run_.T if turned else run_] = 255
    return Image.fromarray(a)


def turned(path, gray):
    """How far the page is turned: by the program's own guess, or, on too little text for one, by which way reads best."""
    said = run(path, gray, "--psm", "0", model="osd")
    turn, sure = re.search(r"Rotate: (\d+)", said), re.search(r"Orientation confidence: ([\d.]+)", said)
    if turn and sure and float(sure[1]) >= 3:
        return int(turn[1])
    def reads(way):
        found = [w for x in words(path, gray.rotate(-way, expand=True)) for w in x if len(w["text"]) > 2]
        return sum(w["sure"] for w in found) / len(found) if found else 0
    upright = reads(0)
    if upright >= GOOD:
        return 0
    best = max((90, 180, 270), key=reads)
    return best if reads(best) > upright + 15 else 0


# ---- reading it

BOX = re.compile(r"bbox (-?\d+) (-?\d+) (-?\d+) (-?\d+)")


def words(path, image):
    """[line [word]], each word with its box, how sure the program was, and other letters it considered."""
    said = run(path, image, "--psm", "6", "-c", "lstm_choice_mode=2", "hocr")
    lines = []
    for chunk in re.split(r"<span class='ocr_(?:line|header|caption|textfloat)'", said)[1:]:
        found = []
        for part in re.split(r"<span class='ocrx_word'", chunk)[1:]:
            head, _, body = part.partition(">")
            box, sure = [int(v) for v in BOX.search(head).groups()], float(re.search(r"x_wconf (\d+)", head)[1])
            told = html.unescape(re.sub(r"<[^>]*>", "", body.partition("<span")[0])).strip()
            if told:
                found.append(dict(text=told, box=box, sure=sure, others=_considered(told, body)))
        if found:
            lines.append(found)
    return lines


def _considered(told, body):
    """The word again with one letter changed, for each letter the program gave real weight to and did not choose."""
    out = []
    groups = re.split(r"id='lstm_choices_[^']*'>", body)[1:]
    letters = [[(html.unescape(c), float(s)) for s, c in re.findall(r"x_confs ([\d.]+)'>([^<]*)</span>", g)] for g in groups]
    letters = [g for g in letters if g and max(g, key=lambda x: x[1])[0].strip()]
    if len(letters) != len(told):
        return out                          # the program's steps do not line up with the letters, so nothing can be said
    for i, group in enumerate(letters):
        out += [told[:i] + c + told[i + 1:] for c, s in group if s >= OFFERED and c.strip() and c != told[i]]
    return out


def joined(views):
    """One set of lines out of several readings. Words that lie in one place are one part, with every reading of it."""
    base = max(views, key=lambda v: sum(w["sure"] for x in v for w in x) / max(1, sum(len(x) for x in v)))
    rest = [[w for x in v for w in x] for v in views if v is not base]
    out = []
    for line in base:
        groups = [[w] for w in line]
        for other in rest:                  # a word of another reading that covers two of ours joins them
            for w in other:
                hit = [g for g in groups if any(_over(w["box"], x["box"]) for x in g)]
                if len(hit) > 1:
                    i = groups.index(hit[0])
                    groups[i:i + len(hit)] = [[x for g in hit for x in g]]
        parts = []
        for g in groups:
            box = _around([w["box"] for w in g])
            told, votes = " ".join(w["text"] for w in g), {}
            votes[told] = [min(w["sure"] for w in g)]
            for other in rest:
                same = sorted((w for w in other if _over(w["box"], box)), key=lambda w: w["box"][0])
                if same:
                    votes.setdefault(" ".join(w["text"] for w in same), []).append(min(w["sure"] for w in same))
            best = max(votes, key=lambda t: (len(votes[t]), sum(votes[t])))
            more = [t for t in sorted(votes, key=lambda t: -sum(votes[t])) if t != best]
            more += [t for w in g if len(g) == 1 for t in w["others"] if t != best and t not in more]
            parts.append(dict(text=best, box=box, sure=min(votes[best]) if len(votes[best]) > 1 else min(votes[best]) * 0.8, others=more[:4]))
        out.append(parts)
    return out


def _over(a, b):
    """Whether two boxes share most of the narrower one's width and at least half the height."""
    wide, high = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
    return wide > 0.5 * max(1, min(a[2] - a[0], b[2] - b[0])) and high > 0.4 * max(1, min(a[3] - a[1], b[3] - b[1]))


def _around(boxes):
    return [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]


def missed(image, lines, high):
    """Marks on the page that lie in no word: drawings, signatures, handwriting the program passed over."""
    import numpy as np
    a = np.asarray(image) < 128
    for w in (w for x in lines for w in x):
        x0, y0, x1, y1 = w["box"]
        a[max(0, y0 - high // 2):y1 + high // 2, max(0, x0 - high // 2):x1 + high // 2] = False
    step = max(8, high)
    rows, cols = a.shape[0] // step, a.shape[1] // step
    if not rows or not cols:
        return []
    ink = a[:rows * step, :cols * step].reshape(rows, step, cols, step).mean(axis=(1, 3)) > 0.03
    left, out = set(zip(*map(lambda v: v.tolist(), np.nonzero(ink)))), []
    while left:                             # squares with ink that touch are one mark
        edge, whole = [left.pop()], []
        while edge:
            r, c = edge.pop()
            whole.append((r, c))
            near = {(r + i, c + j) for i in (-1, 0, 1) for j in (-1, 0, 1)} & left
            left -= near
            edge += near
        if len(whole) >= 4:
            rs, cs = [r for r, _ in whole], [c for _, c in whole]
            out.append([min(cs) * step, min(rs) * step, (max(cs) + 1) * step, (max(rs) + 1) * step])
    return out


def _back(box, matrix, page):
    """A box on the straightened page, as a box on the picture that was sent."""
    a, b, c, d, e, f = matrix
    points = [(a * x + b * y + c, d * x + e * y + f) for x in (box[0], box[2]) for y in (box[1], box[3])]
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return dict(page=page, region=[max(0, round(min(xs))), max(0, round(min(ys))), round(max(xs)), round(max(ys))])


def _then(first, second):
    """The turn that does `second` and then `first`: how a point on the last picture is found on the first one."""
    a, b, c, d, e, f = first
    g, h, i, j, k, l = second
    return (a * g + b * j, a * h + b * k, a * i + b * l + c, d * g + e * j, d * h + e * k, d * i + e * l + f)


def read_page(path, image, page):
    from math import cos, radians, sin
    from PIL import Image, ImageFilter, ImageOps
    gray = even(ImageOps.exif_transpose(image).convert("L"))
    turn = turned(path, gray)
    w, h = gray.size
    where = {0: (1, 0, 0, 0, 1, 0), 90: (0, 1, 0, -1, 0, h), 180: (-1, 0, w, 0, -1, h), 270: (0, -1, w, 1, 0, 0)}[turn]
    if turn:
        gray = gray.rotate(-turn, expand=True)
    angle = tilt(gray)
    if angle:
        x, y, t = gray.width / 2, gray.height / 2, radians(angle)
        spin = (cos(t), -sin(t), x - x * cos(t) + y * sin(t), sin(t), cos(t), y - x * sin(t) - y * cos(t))
        gray = gray.transform(gray.size, Image.AFFINE, spin, Image.BICUBIC, fillcolor=255)
        where = _then(where, spin)
    size = min(3.0, max(1.0, 2200 / gray.width))
    if size > 1:
        gray = gray.resize((round(gray.width * size), round(gray.height * size)), Image.LANCZOS)
        where = _then(where, (1 / size, 0, 0, 0, 1 / size, 0))
    clean = unruled(gray)
    calm = clean.filter(ImageFilter.MedianFilter(3))
    half = clean.resize((round(clean.width * 0.75), round(clean.height * 0.75)), Image.LANCZOS)
    soft = [[dict(w, box=[round(v / 0.75) for v in w["box"]]) for w in x] for x in words(path, half.filter(ImageFilter.GaussianBlur(0.6)))]
    views = [v for v in (words(path, clean), words(path, calm), soft) if v]
    return calm, joined(views) if views else [], where, dict(page=page, turned=turn, tilt=round(angle, 1))


def cells(line, high):
    """Split a line where a wide gap starts a new column."""
    out = [[line[0]]]
    for a, b in zip(line, line[1:]):
        if b["box"][0] - a["box"][2] > WIDE * high:
            out.append([])
        out[-1].append(b)
    return out


def _row(cell, where, page):
    """The words of one place as one item: its text, and for each word where it is and what else it could be."""
    text, parts = "", []
    for w in cell:
        text += " " if text else ""
        note = {} if w["sure"] >= UNSURE and not w["others"] else dict(unsure=True)
        parts.append(dict(start=len(text), end=len(text) + len(w["text"]), at=_back(w["box"], where, page), sure=round(w["sure"] / 100, 3), others=w["others"], **note))
        text += w["text"]
    return item(text, _back(_around([w["box"] for w in cell]), where, page), min(p["sure"] for p in parts), parts=parts)


def read_image(data):
    path = tools()
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = MOST_PIXELS
    try:
        image = Image.open(io.BytesIO(data), formats=FORMATS)
        pages = getattr(image, "n_frames", 1)
        if image.width * image.height > MOST_PIXELS:
            raise Refused(f"unsupported: the picture has more than {MOST_PIXELS} points")
    except Refused:
        raise
    except Exception as e:                      # the picture library raises many kinds of error for broken files
        raise Refused(f"unsupported: not a readable PNG, JPEG or TIFF picture ({type(e).__name__})") from None
    blocks, unsupported, looks = [], [], []
    for page in range(1, min(pages, MOST_PAGES) + 1):
        try:
            image.seek(page - 1)
            straight, lines, where, look = read_page(path, image, page)
        except (OSError, SyntaxError, Image.DecompressionBombError) as e:
            raise Refused(f"unsupported: page {page} is broken ({type(e).__name__})") from None
        looks.append(look)
        heights = sorted(w["box"][3] - w["box"][1] for x in lines for w in x)
        high = heights[len(heights) // 2] if heights else 20
        good = []
        for x in lines:
            if sum(w["sure"] for w in x) / len(x) < FAINT or not re.search(r"\w", "".join(w["text"] for w in x)):
                unsupported.append(dict(at=_back(_around([w["box"] for w in x]), where, page), why="there are marks here that could not be read as text"))
            else:
                good.append(x)
        for box in missed(straight, lines, high):
            unsupported.append(dict(at=_back(box, where, page), why="there are marks here that are not printed text, and they were not read"))
        blocks += _blocks(good, high, where, page)
    if pages > MOST_PAGES:
        unsupported.append(dict(at=dict(page=MOST_PAGES + 1), why=f"only the first {MOST_PAGES} pages are read"))
    if not blocks:
        unsupported.append(dict(at=dict(page=1), why="no text could be read"))
    return dict(format="image", method="characters read from a picture", blocks=blocks, unsupported=unsupported, notes=[], tool=about(path), pages=looks)


def _blocks(lines, high, where, page):
    """Tables where two lines or more have the same columns, and prose for the rest."""
    split, out = [cells(x, high) for x in lines], []
    space = [min(w["box"][1] for w in b) - max(w["box"][3] for w in a) for a, b in zip(lines, lines[1:])]
    usual = sorted(space)[len(space) // 2] if len(space) > 1 else 1.6 * high      # how far apart the lines of this page are anyway
    i = 0
    while i < len(split):
        j = i
        while j < len(split) and len(split[j]) > 1 and _same(split[i], split[j], high):
            j += 1
        if j - i >= 2:
            rows = [[dict(_row(c, where, page), column=n) for n, c in enumerate(r, 1)] for r in split[i:j]]
            for n, r in enumerate(rows, 1):
                for c in r:
                    c["at"] = dict(c["at"], row=n, column=c.pop("column"))
            out.append(dict(kind="table", at=dict(page=page), rows=rows))
            i = j
            continue
        gap = i and space[i - 1] > max(1.6 * high, 1.5 * usual)
        if not out or out[-1]["kind"] != "prose":
            out.append(dict(kind="prose", at=dict(page=page), lines=[]))
        elif gap:
            out[-1]["lines"].append(item("", dict(page=page)))
        out[-1]["lines"].append(_row(lines[i], where, page))
        i += 1
    return out


def _same(a, b, high):
    """Whether two lines have as many columns, each beginning in about the same place."""
    return len(a) == len(b) and all(abs(x[0]["box"][0] - y[0]["box"][0]) < 3 * high for x, y in zip(a, b))
