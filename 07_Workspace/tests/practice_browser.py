"""Exercise the live workspace with temporary project memory and a loopback server."""
import argparse
from contextlib import contextmanager
import json
import os
from pathlib import Path
import socket
import sys
import tempfile
import threading
import time
from uuid import uuid4

import uvicorn
from playwright.sync_api import expect, sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from signed_in import enter  # noqa: E402


@contextmanager
def isolated_server():
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    with tempfile.TemporaryDirectory() as tmp, socket.socket() as sock:
        os.environ["EIC_STATE_DIR"] = tmp
        sock.bind(("127.0.0.1", 0))
        server = uvicorn.Server(uvicorn.Config("bridge.server:app", access_log=False))
        thread = threading.Thread(target=server.run, kwargs={"sockets":[sock]}, daemon=True)
        thread.start()
        deadline = time.monotonic() + 15
        try:
            while not server.started:
                if not thread.is_alive() or time.monotonic() > deadline:
                    raise RuntimeError("Local test server did not start")
                time.sleep(.05)
            yield f"http://127.0.0.1:{sock.getsockname()[1]}"
        finally:
            server.should_exit = True
            thread.join(20)


def run(page, origin, project, captures):
    page.set_default_timeout(25000)
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    enter(page, origin)
    page.locator('#ribbon [data-value="Invent"]').click()
    page.locator("#field-project").fill(project)
    page.get_by_text("Simulator and objectives", exact=True).click()
    page.locator("#field-objectives").fill("available,closing_wear")
    page.locator("#field-settings").fill('{"source":[0.1,1],"wear":[0,1]}')
    page.locator("#field-rounds").fill("4")
    page.locator("#submit").click()
    expect(page.locator(".canvasBody")).to_contain_text("2 of 2 objectives", timeout=30000)
    expect(page.locator(".canvasBody")).to_contain_text("Reasoning across 30 domains")
    expect(page.locator(".canvasBody .choiceCard")).to_have_count(4)
    if captures:
        page.screenshot(path=f"{captures}/practice-{page.viewport_size['width']}.png")
    page.locator(".canvasBody .choiceCard").last.click()
    expect(page.locator(".canvasBody")).to_contain_text("Evidence log")
    page.get_by_role("button", name="Apply method").click()
    assert page.locator("#field-project").input_value() == project
    assert json.loads(page.locator("#field-point").input_value()).keys() == {"wear", "source"}
    page.locator("#submit").click()
    expect(page.locator(".canvasBody")).to_contain_text("No action was executed")
    with page.expect_download() as download:
        page.locator("#output [data-action=export]").click()
    forecast = json.loads(download.value.path().read_bytes())["result"]["data"]
    page.get_by_role("button", name="Record outcome").click()
    assert page.locator("#field-forecast").input_value() == forecast["run"]
    page.locator("#field-observed").fill(str(forecast["selected"]["value"] + 5))
    page.locator("#submit").click()
    expect(page.locator(".canvasBody")).to_contain_text("reassess")
    page.reload()
    page.locator("#header [data-action=search]").click()
    page.locator("#query").fill("eic.memory")
    page.locator('dialog [data-value="eic.memory"]').click()
    page.locator("#field-project").fill(project)
    page.locator("#submit").click()
    expect(page.locator(".canvasBody")).to_contain_text("withdrawn")
    assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
    assert not errors, errors
    print(page.viewport_size, "practice, recall, forecast, export, adverse outcome and withdrawal verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--captures")
    args = parser.parse_args()
    with isolated_server() as origin, sync_playwright() as p:
        browser = p.chromium.launch()
        for w, h in [(1440, 900), (1024, 768), (390, 844), (320, 690)]:
            page = browser.new_page(viewport=dict(width=w, height=h), has_touch=w < 800)
            run(page, origin, uuid4().hex, args.captures)
            page.close()
        page = browser.new_page()
        enter(page, origin)
        page.locator('#ribbon [data-value="Invent"]').click()
        page.locator("#field-rounds").fill("8")
        page.get_by_text("Simulator and objectives", exact=True).click()
        page.locator("#field-objectives").fill("available,charge,shortfall,release,closing_stock,closing_wear")
        page.locator("#submit").click()
        page.get_by_role("button", name="Stop learning").click()
        expect(page.locator(".canvasBody")).to_contain_text("Practice is stopped", timeout=15000)
        print("Cooperative stop verified")
        browser.close()
