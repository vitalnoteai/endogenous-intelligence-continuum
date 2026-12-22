"""The way round for the person at this computer: ask, work, accept, send, report, and what is still open."""
from pathlib import Path
import subprocess
import sys

from test_understanding_api import client, post  # noqa: F401

sys.path += [str(Path(__file__).resolve().parents[2] / "09_EIC_Core" / x) for x in ("", "tests")]
from test_setup import LAMP  # noqa: E402


def call(client, path, body, code=200):
    r = client.post("/api/use/" + path, json=body)
    assert r.status_code == code, r.text
    return r.json()


def test_the_whole_way_round(client, tmp_path):
    id = post(client, "requests", {"text": "Make the lamps work."})["id"]
    at = f"requests/{id}/"
    assert call(client, at + "send", {})["state"] == "held"
    post(client, at + "work", {"description": LAMP})
    assert call(client, at + "send", {})["why"] == ["you have not said yes to it yet"]
    call(client, at + "accept", {})
    sent = call(client, at + "send", {})
    assert sent["state"] == "done"
    made = tmp_path / "understanding/delivered" / sent["where"]
    assert subprocess.run([sys.executable, "-I", str(made)], timeout=60).returncode == 0
    assert call(client, "wake", {})["next"]
    assert call(client, at + "report", {"result": sent["result"], "worked": "yes", "saw": {"copies": False}})["settled"]
    assert call(client, "wake", {}) == {"looked": [], "ask": [], "waiting": 0, "next": None}
    assert client.get("/api/use/requests/" + id).json()["results"][0]["outcome"] == "yes"
    assert (tmp_path / "understanding/owner.key").stat().st_mode & 0o77 == 0


def test_what_is_not_there_says_no_more_than_that(client):
    assert client.get("/api/use/requests/request:7").status_code == 404
    id = post(client, "requests", {"text": "Make the lamps work."})["id"]
    call(client, f"requests/{id}/report", {"result": "none", "worked": "yes"}, 404)
    call(client, f"requests/{id}/report", {"result": "none", "worked": "perhaps"}, 422)
