"""Exercise the running workspace at loopback. --live explicitly enables a public query."""
import argparse
import json
from pathlib import Path
import sys
from urllib.request import Request, urlopen

from playwright.sync_api import expect, sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from bridge import door  # noqa: E402
from signed_in import enter  # noqa: E402

ORIGIN = "http://127.0.0.1:8714"


def check(page, live):
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.set_default_timeout(20000)
    enter(page, ORIGIN)
    expect(page.locator("h1")).to_have_text("Autonomous research")
    page.locator('#ribbon [data-value="Research"]').click()
    page.locator("#field-query").fill("coastal erosion satellite imagery")
    page.locator("#submit").click()
    expect(page.get_by_role("dialog")).to_contain_text("api.crossref.org")
    if live:
        page.get_by_role("button", name="Send request").click()
        expect(page.locator("#response")).to_contain_text("Crossref returned", timeout=20000)
        title = "Search publications"
    else:
        page.get_by_role("button", name="Cancel").click()
        page.locator('#ribbon [data-value="Images"]').click()
        page.locator("#field-title").fill("Counts by sector")
        page.locator("#field-csv_text").fill("Sector,Count\nOak,44\nPine,29")
        page.locator("#submit").click()
        expect(page.get_by_alt_text("Generated chart")).to_be_visible()
        title = "Bar chart"

    page.locator('#output [data-value="Sources"]').click()
    evidence = page.locator(".canvasBody")
    with page.expect_download() as download:
        page.locator("#output [data-action=export]").click()
    receipt = json.loads(download.value.path().read_bytes())
    expect(evidence).to_contain_text(receipt["id"])
    expect(evidence).to_contain_text(receipt["input_sha256"])
    for source in receipt["result"]["sources"]:
        expect(evidence).to_contain_text(source)
    if live:
        rows = receipt["result"]["data"]["rows"]
        assert rows and len(rows) == page.locator('a[href^="https://doi.org/"]').count()
        print(len(rows), "records from", receipt["result"]["sources"][0])
    else:
        assert "Pine" in receipt["result"]["data"]["text"]

    page.locator('#ribbon [data-value="Write"]').click()
    page.locator("#header [data-action=history]").click()
    page.get_by_role("dialog").get_by_text(title, exact=False).click()
    page.locator('#output [data-value="JSON"]').click()
    assert json.loads(page.locator(".canvasBody pre").text_content()) == receipt
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    assert not errors, errors
    print(title, page.viewport_size, "source, export and history verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    mine = {"Authorization": "Bearer " + door.give(door.PASS)}       # the running server has the same key
    with urlopen(Request(ORIGIN + "/openapi.json", headers=mine), timeout=5) as response:
        paths = json.load(response)["paths"]
    with urlopen(Request(ORIGIN + "/api/skills", headers=mine), timeout=5) as response:
        catalog = json.load(response)
    assert all("post" in paths["/api/skills/" + skill["name"]] for skill in catalog)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for width, height in [(1440, 900), (390, 844), (320, 690)]:
            page = browser.new_page(viewport={"width": width, "height": height}, has_touch=width < 800)
            check(page, args.live and width == 1440)
            page.close()
        browser.close()
