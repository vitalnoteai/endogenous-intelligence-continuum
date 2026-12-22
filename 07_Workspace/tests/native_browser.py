"""Exercise stream discovery and a simulated research series with isolated memory."""
import json
from pathlib import Path
import re
from unittest.mock import patch
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright

from practice_browser import isolated_server
from signed_in import enter


def exercise(browser, origin, width):
    project = uuid4().hex
    page = browser.new_page(viewport=dict(width=width, height=844), has_touch=width < 800)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    enter(page, origin)
    expect(page.locator("h1")).to_have_text("Autonomous research")
    expect(page.locator("#field-rounds")).to_have_value("3")
    expect(page.locator("#field-cycles")).to_have_value("1")
    panel = page.locator(".canvasBody")
    for task in ("signals", "labels"):
        page.locator('#header [data-action="search"]').click()
        page.locator("#query").fill("eic.induce")
        page.locator('dialog [data-value="eic.induce"]').click()
        page.locator("#field-project").fill(project)
        path = Path(__file__).resolve().parents[1] / "examples" / (task + ".json")
        page.locator('[type=file][data-target="examples"]').set_input_files(path)
        expect(page.locator("#field-examples")).to_have_value(path.read_text(encoding="utf-8"))
        page.locator("#submit").click()
        expect(panel).to_contain_text("7 of 7 withheld sequences matched in full")
    panel.get_by_text("Procedure 1 · 2 states", exact=True).click()
    expect(panel).to_contain_text("observed histories")
    panel.get_by_role("button", name="Apply procedure").click()
    expect(page.locator("#field-project")).to_have_value(project)
    page.locator("#field-events").fill("a b a b")
    page.locator("#submit").click()
    expect(panel).to_contain_text("Ran 2 learned procedures over 4 events.")
    expect(panel).to_contain_text('["Y","Y","X","X"]')
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    assert not errors, errors
    page.close()
    print(width, "verified discovery, composition, application and layout")


def check_series(browser, origin):
    # Isolated server and browser in one process. This UI check uses recorded
    # fixtures, while verification/native_learning.py runs the original models.
    from test_native import FixturePanel

    page = browser.new_page(viewport=dict(width=1440, height=844))
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    project = uuid4().hex
    enter(page, origin)
    page.locator("#field-project").fill(project)
    page.locator("#field-cycles").fill("2")
    panel = page.locator(".canvasBody")
    with patch("bridge.continuum.native.cycle.Panel", return_value=FixturePanel()):
        page.locator("#submit").click()
        expect(panel).to_contain_text("Completed 2 of 2 cycles", timeout=60000)
    with page.expect_download() as download:
        page.locator("#output [data-action=export]").click()
    data = json.loads(download.value.path().read_bytes())["result"]["data"]
    assert data["executions"] == 480
    assert data["cycles"][1]["incumbent"] == data["cycles"][0]["run"]
    for width in (1440, 320):
        page.set_viewport_size(dict(width=width, height=844))
        page.goto("about:blank")
        page.goto(origin + "/#memory/" + project + "/" + data["run"])
        expect(panel).to_contain_text("480 native executions")
        expect(panel).to_contain_text("Retained")
        expect(panel).to_contain_text("Held")
        panel.get_by_role("button", name="Open cycle 2").click()
        expect(panel).to_contain_text("Native evidence")
        expect(panel.locator("summary").filter(has_text=re.compile("^D[0-9]{2} ·"))).to_have_count(30)
        panel.get_by_role("button", name="Previous cycle").click()
        expect(page.locator("#field-run")).to_have_value(data["cycles"][0]["run"])
        expect(panel).to_contain_text("Native evidence")
        assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
        assert not errors, errors
        print(width, "verified simulated series, export and domain evidence")
    page.close()


if __name__ == "__main__":
    with isolated_server() as url, sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for size in (1440, 390, 320):
            exercise(browser, url, size)
        check_series(browser, url)
        browser.close()
