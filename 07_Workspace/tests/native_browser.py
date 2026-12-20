"""Exercise stream discovery through the browser with isolated memory."""
from pathlib import Path
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright

from practice_browser import isolated_server


def exercise(browser, origin, width):
    project = uuid4().hex
    page = browser.new_page(viewport=dict(width=width, height=844), has_touch=width < 800)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.goto(origin)
    expect(page.locator("h1")).to_have_text("Autonomous research")
    expect(page.locator("#field-rounds")).to_have_value("3")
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


if __name__ == "__main__":
    with isolated_server() as url, sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        for size in (1440, 390, 320):
            exercise(browser, url, size)
        browser.close()
