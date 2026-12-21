"""Run the research skills on temporary projects and reopen the program in the live interface."""
import re
from playwright.sync_api import sync_playwright, expect
from practice_browser import isolated_server


def run(browser, origin, width):
    page = browser.new_page(viewport={"width":width,"height":840})
    errors = []
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto(origin)
    for skill,title in (("problem","Service decisions"),("investigate","Measurement decisions"),
                        ("construct","Building a new program")):
        page.locator('#header [data-action="search"]').click()
        page.locator("#query").fill("eic."+skill)
        page.locator('dialog [data-value="eic.'+skill+'"]').click()
        page.locator("#field-project").fill("phases-"+str(width))
        page.locator("#submit").click()
        expect(page.locator(".canvasBody")).to_contain_text(title,timeout=15000)
        assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    canvas = page.locator(".canvasBody")
    expect(canvas).to_contain_text("Service predictions")
    canvas.get_by_role("button",name="Evidence log").click()
    expect(canvas).to_contain_text("Building a new program")
    page.locator('#header [data-action="search"]').click()
    page.locator("#query").fill("eic.compose")
    page.locator('dialog [data-value="eic.compose"]').click()
    page.locator("#submit").click()
    expect(canvas).to_contain_text("Transfer checks")
    canvas.get_by_role("button",name="Review withdrawal").click()
    assert len(page.locator("#field-withdraw").input_value())==64
    page.locator("#submit").click()
    expect(canvas).to_contain_text("Withdrew 2 records")
    page.locator('#header [data-action="search"]').click()
    page.locator("#query").fill("eic.diagnose")
    page.locator('dialog [data-value="eic.diagnose"]').click()
    page.locator("#submit").click()
    expect(canvas).to_contain_text("Failure analysis")
    expect(canvas).to_contain_text("Sibling 2")
    page.locator('#header [data-action="search"]').click()
    page.locator("#query").fill("eic.generations")
    page.locator('dialog [data-value="eic.generations"]').click()
    page.locator("#field-observations").fill('{"rows":[[1,1,1,1,1,1,1,1,1,1,1,1]],"observations":[]}')
    page.locator("#submit").click()
    expect(canvas).to_contain_text("Recorded attempt 1")
    expect(canvas).to_contain_text("Port turnaround")
    expect(canvas).to_contain_text("New observations")
    expect(canvas.locator('svg[role="img"]')).to_have_count(3)
    canvas.get_by_role("button",name="Evidence log").click()
    expect(canvas).to_contain_text("Computing energy")
    page.locator('#header [data-action="search"]').click()
    page.locator("#query").fill("eic.campaigns")
    page.locator('dialog [data-value="eic.campaigns"]').click()
    page.locator("#submit").click()
    expect(canvas).to_contain_text("Three reviewed campaigns")
    expect(canvas).to_contain_text("Railway freight")
    canvas.get_by_text("Explore all 30 domains",exact=True).click()
    expect(canvas.locator(".serviceMatrix button")).to_have_count(90)
    canvas.locator('.serviceMatrix [data-value="25-2"]').click()
    expect(canvas).to_contain_text("Spatial forecasts and intervals")
    canvas.get_by_role("button",name="New installation").click()
    expect(canvas).to_contain_text("How the new rule was learned",timeout=15000)
    canvas.get_by_role("button",name="New workload").click()
    expect(canvas).to_contain_text("Reused local calibration")
    canvas.get_by_role("button",name="Evidence log").click()
    expect(canvas).to_contain_text("Reused local calibration")
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    assert not errors,errors
    page.locator('#header [data-action="search"]').click()
    page.locator("#query").fill("eic.projects")
    page.locator('dialog [data-value="eic.projects"]').click()
    page.locator("#submit").click()
    expect(canvas).to_contain_text("Written goal")
    expect(canvas).to_contain_text("Aster")
    canvas.get_by_role("button",name="Evidence log").click()
    expect(canvas).to_contain_text("Superseded requirements")
    canvas.get_by_role("button",name="Change requirements").click()
    assert len(page.locator("#field-initial").input_value()) == 32
    page.locator("#field-brief").fill("The new upper limit on total span is 165.")
    page.locator("#submit").click()
    expect(canvas).to_contain_text("Revised brief")
    expect(canvas).to_contain_text("The result changed")
    with page.expect_download() as saving:
        canvas.get_by_role("button", name="Download CSV").click()
    file = saving.value
    assert file.suggested_filename == "gallery.csv"
    assert file.path().read_text().splitlines() == ["id,medium,span","Cliff,oil,110","Fern,ink,50"]
    canvas.get_by_role("button",name="Original project").click()
    expect(canvas).to_contain_text("Aster")
    canvas.get_by_role("button",name="Change requirements").click()
    page.locator("#field-brief").fill("The new upper limit on total span is 1.")
    page.locator("#submit").click()
    expect(canvas).to_contain_text("Delivery held")
    expect(canvas.get_by_role("button", name="Download CSV")).to_have_count(0)
    page.locator('#header [data-action="search"]').click()
    page.locator("#query").fill("eic.projects")
    page.locator('dialog [data-value="eic.projects"]').click()
    page.locator("#field-brief").fill("This is for a small exhibit. Pick exactly two pieces. "
                                     "Maximize total worth. Deliver short.csv with columns id and worth.")
    page.locator('input[data-target="documents"]').set_input_files([
        dict(name="a.csv",mimeType="text/csv",buffer=b"id,weight,price\nFlax,5,5\nWool,4,9\nLinen,3,1\n"),
        dict(name="b.spec",mimeType="text/plain",buffer=b"worth = weight * price\n")])
    expect(page.locator('#field-documents')).to_have_value(re.compile(".*a.csv.*b.spec",re.S))
    page.locator("#submit").click()
    expect(canvas).to_contain_text("Background statements")
    expect(canvas).to_contain_text("Wool")
    expect(canvas).to_contain_text("short.csv")
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    assert not errors,errors
    print("Checked P2 through P9 and project memory at",width)
    page.close()


if __name__ == "__main__":
    with isolated_server() as url,sync_playwright() as s:
        browser=s.chromium.launch()
        for width in (1360,390):
            run(browser,url,width)
        browser.close()
