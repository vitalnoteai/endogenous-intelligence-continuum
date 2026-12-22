"""Verify the same study, domain replay and new input on desktop and narrow mobile."""
import json
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright

from practice_browser import isolated_server
from signed_in import enter


def exercise(browser, origin, project, width):
    page = browser.new_page(viewport=dict(width=width, height=800), has_touch=width < 800)
    errors = []
    page.on("pageerror", lambda exc: errors.append(str(exc)))
    enter(page, origin)
    page.locator('#header [data-action="search"]').click()
    page.locator('#query').fill("eic.reason")
    page.locator('dialog [data-value="eic.reason"]').click()
    expect(page.locator("h1")).to_have_text("Reason across 30 domains")
    page.locator("#field-project").fill(project)
    page.locator("#submit").click()
    panel = page.locator(".canvasBody")
    expect(panel.locator("[data-action=replayDomain]")).to_have_count(30, timeout=30000)
    panel.get_by_text("Inspect the learned procedures").click()
    panel.get_by_text("Fold 1 · procedures in learning order").click()
    expect(panel).to_contain_text("With reuse")
    panel.locator('[data-value="D30"]').click()
    expect(panel).to_contain_text("Resource measurements")
    assert page.locator("#field-domain").input_value() == "D30"
    with page.expect_download() as downloaded:
        page.locator("#output [data-action=export]").click()
    replay = json.loads(downloaded.value.path().read_bytes())["result"]["data"]
    assert replay["domain"] == "D30" and replay["meters"]
    panel.get_by_role("button", name="Study", exact=True).click()
    panel.get_by_role("button", name="Try a new case").click()
    assert page.locator("#field-method").input_value() == replay["method"]
    assert page.locator("#field-project").input_value() == project
    page.locator("#field-case").fill(json.dumps(dict(measures=[
        dict(endpoint="wait", direction="lower", reference=2, probe=1),
        dict(endpoint="travel", direction="lower", reference=3, probe=5),
    ])))
    page.locator("#submit").click()
    expect(panel).to_contain_text("Four procedures agreed")
    expect(panel).to_contain_text("Procedure traces")
    panel.get_by_role("button", name="Study", exact=True).click()
    expect(panel).to_contain_text("Evidence log")
    if width == 1440:
        page.locator('#ribbon [data-value="Invent"]').click()
        assert page.locator("#field-project").input_value() == project
        page.locator("#field-rounds").fill("1")
        page.locator("#submit").click()
        expect(panel.locator('.choiceCard[data-action="inspect"]')).to_have_count(1, timeout=30000)
        panel.locator('.choiceCard[data-action="inspect"]').click()
        expect(panel).to_contain_text("Reasoning at the time of the trial")
        panel.get_by_role("button", name="Review procedure").click()
        expect(panel.locator("[data-action=replayDomain]")).to_have_count(30)
    page.goto("about:blank")
    page.goto(origin + "/#memory/" + project + "/" + replay["method"])
    expect(panel.locator("[data-action=replayDomain]")).to_have_count(30)
    assert page.locator("#field-project").input_value() == project
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    assert not errors, errors
    page.close()
    print(width, "verified grouped study, replay, export, fresh case, history and layout")


if __name__ == "__main__":
    with isolated_server() as origin, sync_playwright() as p:
        browser = p.chromium.launch()
        project = uuid4().hex
        for width in (1440, 1024, 390, 320):
            exercise(browser, origin, project, width)
        browser.close()
