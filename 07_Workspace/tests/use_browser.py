"""One person, one browser, the whole way: sign in, ask, describe, say yes, get the file, not used yet, report, and the next question.

Run it from 07_Workspace: python -B tests/use_browser.py [--captures folder]
"""
import argparse
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

from practice_browser import isolated_server
from signed_in import enter


def fill(page):
    """By hand, field by field, as a person without a file would."""
    at = lambda path: page.locator(f'[data-at="{path}"]')  # noqa: E731
    at("name").fill("Two drivers, one van")
    at("things.0.name").fill("driver")
    at("things.0.count").fill("2")
    page.locator('[data-use="more"][data-key="things"]').click()
    at("things.1.name").fill("van")
    at("facts.0.a").select_option("driver")
    at("facts.0.name").fill("drives")
    at("facts.0.b").select_option("van")
    for i, (name, now, then) in enumerate((("start", "", "1"), ("stop", "1", ""))):
        if i:
            page.locator('[data-use="more"][data-key="actions"]').click()
        at(f"actions.{i}.by").select_option("driver")
        at(f"actions.{i}.name").fill(name)
        at(f"actions.{i}.if1").select_option("drives")
        at(f"actions.{i}.is1").select_option(now)
        at(f"actions.{i}.then1").select_option("drives")
        at(f"actions.{i}.to1").select_option(then)
    at("never.0.fact").select_option("drives")
    page.locator('[data-able="drives"]').check()


def run(browser, origin, width, captures):
    page = browser.new_page(viewport=dict(width=width, height=900), has_touch=width < 800, device_scale_factor=2, accept_downloads=True)
    page.set_default_timeout(8000)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("console", lambda m: m.type == "error" and errors.append(m.text))
    shot = lambda name: captures and page.screenshot(path=str(Path(captures) / f"{width}-{name}.png"), full_page=True)  # noqa: E731

    enter(page, origin, "/ask")
    page.locator("#words").fill("Two drivers share one van. Work out how they never both drive it.")
    page.locator("#newRequest button").click()
    page.get_by_text("Describe the situation").click()
    if width < 800:
        page.get_by_role("button", name="Fill in an example").click()
        expect(page.locator('[data-at="actions.1.name"]')).to_have_value("give back")
    else:
        fill(page)
    shot("1-form")
    page.get_by_role("button", name="Work it out").click()
    yes = page.get_by_role("button", name="I say yes to this")
    expect(yes).to_be_visible(timeout=60000)
    expect(page.locator(".steps > li").first).to_be_visible()
    assert page.get_by_text("Larger numbers are not proven").count() == (width < 800)      # two drivers and one van were asked for and checked
    shot("2-steps")
    yes.click()
    page.locator('[name="after"]').fill("1")
    page.get_by_role("button", name="Get the result").click()
    reached = page.locator(".reached dd")
    expect(reached).to_have_text(["yes, read back", "not known", "not known", "not known"])
    expect(page.get_by_role("button", name="Get the result")).to_have_count(0)
    with page.expect_download() as got:
        page.get_by_role("link", name="Download the file").click()
    text = got.value.path().read_text(encoding="utf-8")
    assert "How it is done:" in text
    compile(text, "result", "exec")
    shot("3-delivered")

    page.get_by_text("How did it go?").click()
    page.get_by_label("I have not used it yet").check()
    page.get_by_role("button", name="Tell EIC").click()
    expect(reached).to_have_text(["yes, read back", "not known", "not yet", "not known"])
    page.get_by_text("How did it go?").click()
    page.locator('[data-use-form="report"] [value="partly"]').check()
    page.locator('[name="saw"][value="halfway"]').check()
    page.locator('[data-use-form="report"] [name="note"]').fill("One forgot to write it down")
    shot("4-report")
    page.get_by_role("button", name="Tell EIC").click()
    expect(reached).to_have_text(["yes, read back", "not known", "yes", "partly"])
    shot("5-reported")
    page.reload()
    expect(reached).to_have_text(["yes, read back", "not known", "yes", "partly"])
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "the page is wider than the screen"
    assert not errors, errors
    page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--captures")
    args = parser.parse_args()
    with isolated_server() as origin, sync_playwright() as p:
        browser = p.chromium.launch()
        stranger = browser.new_page()
        assert stranger.goto(origin + "/ask").status == 401
        expect(stranger.locator("h1")).to_have_text("This browser is not signed in")
        for width in (1280, 390):
            run(browser, origin, width, args.captures)
        browser.close()
    print("Signed in, described, worked out, delivered, reported: desktop and phone width")
