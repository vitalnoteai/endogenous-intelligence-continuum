"""Exercise actual search, application and withdrawal on desktop and narrow touch layouts."""
import json
from uuid import uuid4
from playwright.sync_api import expect, sync_playwright
from practice_browser import isolated_server
from signed_in import enter


def run(browser, url, width):
    from verification.examiners.rebuild import load
    project = uuid4().hex
    page = browser.new_page(viewport={"width": width, "height": 850})
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    enter(page, url)
    page.locator('#header [data-action="search"]').click()
    page.locator("#query").fill("eic.invent")
    page.locator('dialog [data-value="eic.invent"]').click()
    expect(page.locator("h1")).to_have_text("Learn how to search")
    page.locator("#field-project").fill(project)
    page.locator("#field-examples").fill(json.dumps(dict(rows=load()[:180])))
    page.locator("#submit").click()
    panel = page.locator(".canvasBody")
    expect(panel).to_contain_text("After resetting task memory", timeout=35000)
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    panel.get_by_role("button", name="Try a history").click()
    run_id = page.locator("#field-method").input_value()
    assert len(run_id) == 32
    page.locator("#submit").click()
    expect(panel).to_contain_text("Votes")
    panel.get_by_role("button", name="Source study").click()
    expect(panel).to_contain_text("Review and ontology")
    panel.get_by_role("button", name="Withdraw study").click()
    expect(page.locator("#field-method")).to_have_value(run_id)
    page.locator("#submit").click()
    expect(panel).to_contain_text("Withdrew 2 linked records")
    page.locator('#header [data-action="search"]').click()
    page.locator("#query").fill("eic.pilots")
    page.locator('dialog [data-value="eic.pilots"]').click()
    page.locator("#field-project").fill(project)
    page.locator("#field-cohorts").fill("1")
    page.locator("#submit").click()
    expect(panel).to_contain_text("What EIC learned", timeout=15000)
    panel.get_by_text("Rail freight · inspect plans", exact=True).click()
    panel.get_by_text("Group 1 · base · valid", exact=True).first.click()
    expect(panel).to_contain_text("Original order")
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    if width != 390:
        panel.get_by_role("button", name="Evolve learning rules").click()
        expect(page.locator("h1")).to_have_text("Evolve learning rules")
        page.locator("#submit").click()
        expect(panel).to_contain_text("Round 3", timeout=30000)
        panel.get_by_text("Tested edits", exact=True).first.click()
        assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
        panel.get_by_role("button", name="Check learning rules").click()
        expect(page.locator("h1")).to_have_text("Check learning rules")
        page.locator("#submit").click()
        expect(panel).to_contain_text("Cost inversions", timeout=30000)
        panel.get_by_role("button", name="Source rounds").click()
        expect(panel).to_contain_text("Round 3")
        panel.get_by_role("button", name="Initial rehearsal").click()
        expect(panel).to_contain_text("What EIC learned")
    assert not errors, errors
    page.close()
    print(width, "verified learning, prediction, inspection, withdrawal and pilot plans")


if __name__ == "__main__":
    with isolated_server() as origin, sync_playwright() as p:
        browser = p.chromium.launch()
        for width in (1440, 390, 320):
            run(browser, origin, width)
        browser.close()
