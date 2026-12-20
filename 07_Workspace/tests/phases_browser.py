"""Run all three additions on temporary projects and reopen the program in the live interface."""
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
    assert not errors,errors
    print("Checked service decisions, questions, construction and memory at",width)
    page.close()


if __name__ == "__main__":
    with isolated_server() as url,sync_playwright() as s:
        browser=s.chromium.launch()
        for width in (1360,390):
            run(browser,url,width)
        browser.close()
