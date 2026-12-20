"""Compare the approved offline handoff and preview in isolated Chromium contexts."""
import argparse
import csv
import hashlib
import re
from base64 import b64decode
from datetime import datetime, timezone
from pathlib import Path
from tempfile import mkdtemp
from xml.etree import ElementTree

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = ROOT / "reference/EIC-Reference.html"
PREVIEW = ROOT / "preview/index.html"
APPROVED = "67745235fcea7dcc69eb8fad207ab1b320f5c65bc3e3901ca2cd6630bd82e95a"
PRIMARY = [(1440, 900), (1024, 768), (390, 844), (320, 690)]
BOUNDARIES = [(w, 820) for w in (1101, 1100, 1099, 801, 800, 799)]
EXTRA = [(w, 821) for w in (1680, 1679, 1231, 1230, 961, 960, 421, 420, 396, 395, 375, 374, 363, 362)]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def check_assets(exact):
    original = REFERENCE.read_bytes()
    assert digest(original) == APPROVED, "The comparison source differs from the recorded handoff"
    if not exact:
        return
    files = [
        "brand/vector.svg", "brand/eic-vector-cut.svg",
        "preview/fonts/inter-regular.ttf", "preview/fonts/inter-semibold.ttf",
        "preview/fonts/space-grotesk.ttf", "brand/eic-vector-cut.svg", "preview/demo/site.png",
    ]
    embedded = re.findall(rb"data:[^;]+;base64,([A-Za-z0-9+/=]+)", original)
    assert len(embedded) == len(files)
    for asset, path in zip(embedded, files):
        assert b64decode(asset) == (ROOT / path).read_bytes(), path


def check_layout(page, width, height):
    signature = page.locator("header .eic-signature").bounding_box()
    size = (24 if width <= 374 else 27 if width <= 420 else 30 if width <= 800
            else 33 if height <= 820 else 38)
    assert (signature["width"], signature["height"]) == (3 * size, size)
    assert page.locator(".assistant-brand img").bounding_box()["height"] == 27
    assert page.locator("#side").is_visible() == (width > 1100)
    assert page.locator("#mobileTabs").is_visible() == (width <= 800)
    assert page.locator("#output").is_visible() == (width > 800)
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    for name in ("Research", "Discover", "Invent", "Validate"):
        icon = page.get_by_role("button", name=name, exact=True).locator("path")
        path = ElementTree.parse(ROOT / f"brand/{name}.svg").getroot()[0]
        for key, value in path.attrib.items():
            assert icon.get_attribute(key) == value, (name, key)


def check_motion(page, width):
    for reduced in (True, False):
        page.emulate_media(reduced_motion="reduce" if reduced else "no-preference")
        properties = page.evaluate("""() => {
            const style = s => getComputedStyle(document.querySelector(s));
            return [style('.steps button').transitionDuration, style('#side').transitionDuration,
                    style('#bar').transitionDuration, style('.spin').animationDuration,
                    style('#toast').transitionDuration];
        }""")
        active = ["0.16s, 0.16s", "0.18s" if width <= 1100 else "0s", "0.28s", "1.4s", "0.2s"]
        assert properties == (["0s"] * 5 if reduced else active), properties


def capture(browser, source, dimensions, directory, exact):
    width, height = dimensions
    page = browser.new_page(viewport={"width": width, "height": height},
                            device_scale_factor=1, offline=True)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("requestfailed", lambda request: errors.append(request.url[:80]))
    page.set_default_timeout(5000)
    page.clock.install(time=datetime(2026, 1, 1, tzinfo=timezone.utc))
    page.clock.pause_at(datetime(2026, 1, 1, 0, 0, 5, tzinfo=timezone.utc))
    page.goto(source.as_uri())
    hashes = {}

    def snap(label):
        page.mouse.move(1, 1)
        page.evaluate("""async exact => {
            await document.fonts.ready;
            await Promise.all([...document.images].map(image => image.decode()));
            if (exact && [...document.fonts].filter(font => font.status === 'loaded').length !== 3)
                throw new Error("Expected both Inter faces and Space Grotesk");
        }""", exact)
        name = f"{width}x{height}-{label}"
        png = page.screenshot(path=directory / f"{name}.png", animations="disabled", caret="hide")
        hashes[name] = digest(png)
        assert not errors, (source.name, name, errors)

    snap("prompt")
    if exact:
        check_layout(page, width, height)
    if dimensions not in EXTRA:
        toggle = page.get_by_title("Toggle navigation")
        toggle.click()
        snap("navigation")
        toggle.click()
        if dimensions in PRIMARY:
            page.locator(".draft").get_by_text("Context").click()
            snap("context")
            page.keyboard.press("Escape")
            if page.locator("#mobileTabs").is_visible():
                page.locator("#mobileTabs button").last.click()
                snap("source")
                page.locator("#mobileTabs button").first.click()

        page.locator(".steps button").nth(1).click()
        if exact:
            check_motion(page, width)
        for step, tab in enumerate(("Site.jpg", "Loads.csv", "3D model", "Test", "3D model")):
            page.clock.run_for(3200 if step == 0 else 6000)
            if exact:
                assert page.locator(".tabs .on").inner_text() == tab
            if dimensions in PRIMARY or step == 2:
                snap(f"working-{step + 1}")
            if step == 2:
                page.get_by_title("Pause", exact=True).click()
                snap("paused")
                page.get_by_title("Resume", exact=True).click()
        page.clock.run_for(6600)
        assert page.locator(".steps [aria-current]").inner_text().endswith("Result")
        snap("result")
        if dimensions in PRIMARY:
            if page.locator("#mobileTabs").is_visible():
                page.locator("#mobileTabs button").first.click()
                snap("reply")
                page.locator("#mobileTabs button").last.click()
            for _ in range(3):
                page.locator("#battery").press("ArrowLeft")
            snap("edited")
            page.locator(".tabs").get_by_text("Test", exact=True).click()
            snap("validation")
            page.locator(".canvasHead").get_by_text("Export").click()
            snap("export")
    page.close()
    return hashes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, help="Screenshot directory (default: temporary directory)")
    parser.add_argument("--exact", action="store_true",
                        help="Audit the initial reproduction, including assets, geometry and motion")
    args = parser.parse_args()
    directory = args.out or Path(mkdtemp(prefix="eic-visual-"))
    print(f"Captures in {directory}", flush=True)
    check_assets(args.exact)
    for side in ("reference", "preview"):
        (directory / side).mkdir(exist_ok=True, parents=True)
    differences = []
    count = 0
    with sync_playwright() as p, (directory / "comparisons.csv").open("w", newline="") as report:
        # Repaint full tiles to avoid rounding differences from partial updates at curved edges.
        browser = p.chromium.launch(args=["--disable-partial-raster", "--disable-gpu",
                                          "--disable-gpu-rasterization"])
        print(f"Chromium {browser.version} at 1x", flush=True)
        writer = csv.writer(report, lineterminator="\n")
        writer.writerow(["capture", "reference_sha256", "preview_sha256", "identical"])
        for dimensions in PRIMARY + BOUNDARIES + EXTRA:
            expected = capture(browser, REFERENCE, dimensions, directory / "reference", args.exact)
            actual = capture(browser, PREVIEW, dimensions, directory / "preview", args.exact)
            # A changed breakpoint can add or remove a separate phone view.
            names = list(dict.fromkeys([*expected, *actual]))
            for name in names:
                same = expected.get(name) == actual.get(name)
                writer.writerow([name, expected.get(name), actual.get(name), same])
                if not same:
                    differences.append(name)
            count += len(names)
            print(f"{dimensions}: {len(names)} views, {len(differences)} cumulative differences", flush=True)
        browser.close()
    if differences:
        print(f"Review {len(differences)} of {count} views: {', '.join(differences)}")
        if args.exact:
            raise SystemExit("The preview differs from the initial reproduction")
    else:
        print(f"PASS: {count} byte-identical PNG pairs")


if __name__ == "__main__":
    main()
