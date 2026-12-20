"""Exercise the offline Vector Cut demo through its public controls."""

import argparse
import csv
import re
from pathlib import Path
from tempfile import TemporaryDirectory

from playwright.sync_api import TimeoutError as PlaywrightTimeoutError
from playwright.sync_api import expect, sync_playwright


PREVIEW = Path(__file__).resolve().parents[1] / "preview" / "index.html"
REFERENCE = PREVIEW.parents[1] / "reference" / "EIC-Reference.html"


def button(scope, name):
    return scope.get_by_role("button", name=name, exact=True)


def download(page, option):
    button(page, "Write").click()
    with page.expect_download() as pending:
        button(page.get_by_role("dialog"), option).click()
    return pending.value.path().read_bytes()


def import_loads(page, control, label, failures, data=None):
    payload = {"name": "independent.csv", "mimeType": "text/csv", "buffer": data}
    try:
        with page.expect_file_chooser(timeout=1200) as chooser:
            control.click()
    except PlaywrightTimeoutError:
        failures.append(f"{label} did not open a file chooser")
        # Keep checking the actual parser even when a source click handler fails.
        if data is not None:
            print(f"Testing {label} data directly through the file input")
            page.locator("input[type=file]").set_input_files(payload)
    else:
        chooser.value.set_files([] if data is None else payload)


def lifecycle(page):
    page.keyboard.press("Control+k")
    page.get_by_role("searchbox").fill("Hourly test")
    expect(button(page, "Hourly test")).to_be_visible()
    page.get_by_role("searchbox").clear()
    page.keyboard.press("Escape")
    expect(page.get_by_role("dialog")).to_be_hidden()
    draft = page.get_by_role("textbox", name="Example prompt")
    draft.press("Enter")
    button(page, "Pause").first.click()
    expect(button(page, "Paused")).to_be_visible()
    button(page, "Build").click()
    expect(button(page, "Manual")).to_be_visible()
    button(page, "Resume").first.click()
    expect(button(page, "1 running")).to_be_visible()
    page.reload()
    expect(button(page, "Paused")).to_be_visible()
    expect(button(page, "Manual")).to_be_visible()
    button(page, "Stop run").click()
    button(page, "Stop and edit prompt").click()
    expect(draft).to_be_visible()
    page.get_by_role("button", name=re.compile(r"^3\s*Result$")).click()
    expect(button(page, "Complete")).to_be_visible()


def check_result(page, capacity, demand):
    # Use hundredths of a kWh. The fixture retains 80% at 90% efficiency.
    usable = 72 * capacity
    margin = usable - demand
    label = "Headroom" if margin >= 0 else "Deficit"
    button(page, "Build").click()
    slider = page.get_by_role("slider", name=re.compile("^Battery"))
    expect(slider).to_have_value(str(capacity))
    chat = page.locator("section").filter(has=button(page, "Open model"))
    model = page.locator("section").filter(has=slider)
    for panel in (chat, model):
        for value in (demand, usable, abs(margin)):
            expect(panel).to_contain_text(f"{value / 100:.2f} kWh")
        expect(panel).to_contain_text(label)
        expect(panel).to_contain_text(f"{capacity} kWh")
    button(page, "View test").click()
    validation = page.locator("section").filter(has_text="Zero-sunlight test")
    for value in (demand, usable, abs(margin)):
        expect(validation).to_contain_text(f"{value / 100:.2f} kWh")
    expect(validation).to_contain_text(label)
    rows = validation.get_by_role("row")
    expect(rows).to_have_count(25)
    expect(rows.last).to_contain_text("Pass" if margin >= 0 else "Shortfall")


def model_controls(page):
    button(page, "Build").click()
    option = "Current model view · PNG"
    baseline = download(page, option)
    assert baseline.startswith(b"\x89PNG\r\n\x1a\n")
    page.get_by_label(re.compile("^Solar station 3D model")).press("ArrowRight")
    rotated = download(page, option)
    button(page, "Zoom in").click()
    zoomed = download(page, option)
    button(page, "Explode assembly").click()
    exploded = download(page, option)
    assert len({baseline, rotated, zoomed, exploded}) == 4
    button(page, "Reset view").click()
    assert download(page, option) == baseline


def desktop(page):
    failures = []
    dialog = page.get_by_role("dialog")
    import_loads(page, button(page, "Import hourly CSV"), "Prompt attachment", failures)
    import_loads(page, button(page, "Use my CSV"), "Use my CSV", failures)
    button(page, "Working context").click()
    import_loads(page, button(dialog, "Import hourly CSV"), "Working context", failures)
    button(page, "Connected apps").click()
    import_loads(page, button(dialog, "Import CSV"), "Connected apps", failures)
    lifecycle(page)
    check_result(page, 18, 1200)
    model_controls(page)
    steer = page.get_by_role("textbox", name="Change hours or capacity")
    steer.fill("Try 15 kWh")
    steer.press("Enter")
    check_result(page, 15, 1200)
    brief = download(page, "Design brief · Markdown").decode()
    assert "Capacity: 15 kWh" in brief and "Margin: -1.20 kWh" in brief
    button(page, "Run history").click()
    button(page, "18 kWh · 24 h · 20% reserve · 90% efficiency").click()
    check_result(page, 18, 1200)

    import_loads(page, button(page, "Import hourly CSV"), "Result attachment", failures, b"hour,load_kw\n0,-1\n")
    expect(page.get_by_role("dialog")).to_contain_text("Check the CSV format")
    button(page, "Close").click()
    check_result(page, 18, 1200)
    # A different load profile, generated independently of the sample.
    loads = [42 + 2 * (11 * hour % 24) for hour in range(24)]
    data = "hour,load_kw\n" + "\n".join(f"{i},{v / 100:.2f}" for i, v in enumerate(loads))
    button(page, "Analyze").click()
    import_loads(page, button(page, "Import CSV"), "Analyze", failures, data.encode())
    expect(page.get_by_role("heading", name="independent.csv")).to_be_visible()
    capacity = next(n for n in range(3, 49, 3) if 72 * n >= sum(loads))
    check_result(page, capacity, sum(loads))
    profile = download(page, "Load profile · CSV").decode().splitlines()
    assert [round(float(r["load_kw"]) * 100) for r in csv.DictReader(profile)] == loads
    audit = download(page, "Hourly test · CSV").decode().splitlines()
    remaining = capacity * 72
    for i, (load, row) in enumerate(zip(loads, csv.DictReader(audit), strict=True), 1):
        remaining -= load
        assert row == {"hour": str(i), "load_kw": f"{load / 100:.2f}",
                       "available_after_kwh": f"{remaining / 100:.2f}", "check": "Pass"}

    # The first twelve readings repeat on a 36 h test. After the reserve
    # change, the smallest 3 kWh increment covering 23.16 kWh is 39 kWh.
    for action, energy in [
        ("Try 15 kWh", "10.80 kWh"),
        ("Test 36 hours", "23.16 kWh"),
        ("Use 30% reserve", "9.45 kWh"),
        ("Auto-size the battery", "24.57 kWh"),
    ]:
        steer.fill("help")
        steer.press("Enter")
        button(dialog, action).click()
        if steer.input_value() == "help":
            failures.append(f"Guide this simulation > {action} did not apply")
        else:
            expect(page.locator("#thread").get_by_text(action, exact=True)).to_be_visible()
            expect(page.locator("#metrics")).to_contain_text(energy)
    return failures


def narrow_touch(page):
    button(page, "Toggle navigation").tap()
    expect(button(page, "New chat")).to_be_visible()
    button(page, "Toggle navigation").tap()
    button(page, "Workspace").tap()
    expect(page.get_by_role("heading", name="Source preview")).to_be_visible()
    button(page, "Conversation").tap()
    ribbon = page.get_by_role("navigation", name="Capabilities")
    capabilities = "Chat Research Discover Invent Validate Write Images Video Audio Slides Code Analyze Build Automate"
    expect(ribbon.get_by_role("button")).to_have_count(14)
    dialogs = {"Research": "Working context", "Discover": "Compare battery sizes",
               "Audio": "Speech output is unavailable here.",
               "Write": "Export current design", "Code": "Energy calculation", "Automate": "Automatic tests"}
    assert not page.evaluate("'speechSynthesis' in window")
    for name in capabilities.split():
        control = button(ribbon, name)
        control.scroll_into_view_if_needed()
        control.tap()
        if name in dialogs:
            expect(page.get_by_role("dialog")).to_contain_text(dialogs[name])
            button(page, "Close").tap()
        elif name == "Chat":
            expect(button(page, "Send prompt")).to_be_visible()
        elif name == "Validate":
            expect(page.get_by_role("heading", name="Zero-sunlight test")).to_be_visible()
        elif name in ("Invent", "Build", "Video", "Slides"):
            expect(button(page, "Zoom in")).to_be_visible()
            if name == "Video":
                control.tap()
            if name == "Slides":
                expect(ribbon).to_be_hidden()
                button(page, "Toggle expanded view").tap()
        elif name in ("Images", "Analyze"):
            expect(button(page, "Use my CSV" if name == "Images" else "Import CSV")).to_be_visible()


def check_isolation(browser):
    page = browser.new_page(offline=True)
    page.goto(REFERENCE.as_uri())
    page.locator(".steps button").last.click()
    page.goto(PREVIEW.as_uri())
    expect(button(page, "Send prompt")).to_be_visible()
    button(page, "Run history").click()
    expect(page.get_by_role("dialog")).to_contain_text("No completed tests yet")
    page.goto(REFERENCE.as_uri())
    expect(button(page, "Complete")).to_be_visible()
    page.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("html", nargs="?", type=Path, default=PREVIEW)
    parser.add_argument("--expect-source-defects", action="store_true",
                        help="Require the original six file chooser and four guided command errors")
    args = parser.parse_args()
    url = args.html.resolve(strict=True).as_uri()
    failures = []
    with TemporaryDirectory() as downloads, sync_playwright() as playwright:
        # Exercise the real Audio fallback without playing speech on the host.
        browser = playwright.chromium.launch(headless=True, downloads_path=downloads,
                                             args=["--disable-speech-api"])
        if args.html.resolve() == PREVIEW:
            check_isolation(browser)
        for test, width, height in [(desktop, 1440, 900), (narrow_touch, 320, 690)]:
            context = browser.new_context(offline=True, has_touch=test is narrow_touch,
                                          viewport={"width": width, "height": height})
            page = context.new_page()
            page.set_default_timeout(5000)
            errors = []
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(url)
            issues = test(page) or []
            for issue in issues:
                print(f"Observed failure: {issue}")
            # Inline HTML handlers in the original resolve id as the button property.
            assert errors == ["id is not a function"] * len(issues), errors
            failures.extend(issues)
            context.close()
            print(f"{test.__name__} ({width} x {height}) finished with {len(issues)} failures")
        browser.close()
    if args.expect_source_defects:
        if len(failures) != 10:
            raise SystemExit(f"Expected all 10 original failures, observed {len(failures)}")
        print("Reproduced the 10 original 'id is not a function' failures. Other checks passed.")
    elif failures:
        raise SystemExit(f"{len(failures)} interactions failed with 'id is not a function'")
    else:
        print("PASS all interaction checks")


if __name__ == "__main__":
    main()
