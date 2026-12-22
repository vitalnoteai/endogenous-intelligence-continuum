"""Check language inspection and application in an isolated, synthetic project."""
import json
from contextlib import closing
from uuid import uuid4

from playwright.sync_api import expect, sync_playwright

from practice_browser import isolated_server
from signed_in import enter


def fixture(project):
    # Only the interface needs fixture data. The scientific verification script
    # separately exercises real discovery, previous EIC and all native arms.
    from bridge.continuum.journal import Journal
    from bridge.continuum.language import runtime
    entry, selected = runtime.generalize(["scan", ["add", "prior", "hit"]])
    growth = dict(selected=selected, origin="base", tried=dict(base=50, reuse=0),
                  additions=[entry["name"]], candidates=[])
    score = dict(correct=3, n=4, macro=.75, grouped=.75)
    blocks = [dict(number=i, scores=dict(evolved=score), growth=growth, seal="fixture",
                   forecasts=dict(evolved=dict(example=dict(test=["ties"]))),
                   replications=dict(example=[dict(events=dict(test=dict(response="ties")))])) for i in (1, 2, 3)]
    model = dict(type="evolution", state="trial", target="Interface fixture", complete=True, scope="mock",
                 library=[entry], selected=selected, executions=0,
                 catalog=dict(example=dict(name="Fixture", goals=dict(test="higher"))),
                 decision=dict(passed=[True] * 3, totals=dict(evolved=score),
                               profiles=dict(example=dict(n=3, evolved=3))), blocks=blocks)
    with closing(Journal(project)) as journal:
        journal.begin("evolution")
        with journal.commit(model) as write:
            write("INSERT INTO bindings VALUES(?,?)", (model["scope"], journal.run))
    return model


def check(browser, url, width):
    project = uuid4().hex
    model = fixture(project)
    page = browser.new_page(viewport=dict(width=width, height=844))
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    enter(page, url)
    page.locator('#header [data-action="search"]').click()
    page.locator("#query").fill("eic.evolve")
    page.locator('dialog [data-value="eic.evolve"]').click()
    expect(page.locator("h1")).to_have_text("Expand the reasoning language")
    expect(page.locator("#field-workers")).to_have_value("4")
    panel = page.locator(".canvasBody")
    link = url + "/#memory/" + project + "/" + model["run"]
    page.goto(link)
    expect(panel).to_contain_text("3 of 3 blocks passed")
    panel.get_by_role("button", name="Test frozen program").click()
    expect(page.locator("#field-method")).to_have_value(model["run"])
    expect(page.locator("#field-project")).to_have_value(project)
    page.goto("about:blank")
    page.goto(link)
    panel.get_by_text(model["selected"][0] + "($0)", exact=True).click()
    panel.get_by_role("button", name="Use operation").click()
    form = page.locator("#field-case")
    request = json.loads(form.input_value())
    request["inputs"] = [[2, 3, 1]]
    form.fill(json.dumps(request))
    page.locator("#submit").click()
    expect(panel).to_contain_text("[2,5,6]")
    page.goto("about:blank")
    page.goto(link)
    panel.get_by_role("button", name="Predict a symbol").click()
    form.fill(json.dumps(dict(query=2, events=[["left", 2, 0], ["left", 2, 1], ["right", 1, 1]])))
    page.locator("#submit").click()
    expect(panel).to_contain_text("Predicted the next symbol as left")
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    assert not errors, errors
    page.close()
    print(width, "verified program, operator and prediction views")


if __name__ == "__main__":
    with isolated_server() as origin, sync_playwright() as p:
        browser = p.chromium.launch()
        for w in (1440, 390, 320):
            check(browser, origin, w)
        browser.close()
