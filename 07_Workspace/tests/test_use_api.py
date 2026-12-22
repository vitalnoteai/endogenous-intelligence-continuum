"""The way round for the person at this computer: ask, work, accept, send, report, and what is still open."""
import json
from pathlib import Path
import subprocess
import sys
import time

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
    assert call(client, at + "work", {"description": LAMP})["report"]["state"] == "waiting"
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


KEY = dict(name="One key", things=[dict(name="person", count=5), dict(name="key", count=1)], facts=[dict(name="has", of=["person", "key"])],
           actions=[dict(name="take", by="person", needs=[dict(fact="has", yes=False)], sets=[dict(fact="has")]),
                    dict(name="return", by="person", needs=[dict(fact="has")], sets=[dict(fact="has", yes=False)])],
           never=[dict(fact="has")], able=["has"])


def test_a_situation_from_the_form_becomes_steps_and_a_file(client, tmp_path):
    id = post(client, "requests", {"text": "Share the key without two people having it."})["id"]
    at = f"requests/{id}/"
    made = call(client, at + "work", {"situation": KEY})
    assert made["report"]["state"] == "waiting" and "module" not in made["report"]
    assert made["report"]["beyond"] == {"person": 5}                  # five were asked for, and fewer were checked
    assert {"take", "return it"} <= {m["name"] for m in made["steps"]["moves"]}
    assert call(client, at + "accept", {"yes": True})["report"]["state"] == "finished"
    sent = call(client, at + "send", {"after": 2})
    r = client.get(f"/api/use/{at}results/{sent['result']}")
    assert r.status_code == 200 and "How it is done:" in r.text and "attachment" in r.headers["content-disposition"]
    row = client.get("/api/use/requests/" + id).json()["results"][0]
    assert (row["arrived"], row["usable"], row["used"], row["outcome"], row["current"]) == (True, None, None, None, True)
    assert call(client, at + "reached", {"result": sent["result"], "used": False, "ask_in": 4}) == {"taken": True, "gone": False}
    next((tmp_path / "understanding/delivered").rglob("*.py")).unlink()
    assert client.get(f"/api/use/{at}results/{sent['result']}").status_code == 404
    assert call(client, at + "reached", {"result": sent["result"], "usable": False})["gone"]
    assert call(client, at + "send", {})["state"] == "done"


def test_a_second_request_about_other_things_is_not_held_up_by_the_first(client):
    van = json.loads(json.dumps(KEY).replace("person", "driver").replace('"key"', '"van"'))
    for one in (van, KEY):
        id = post(client, "requests", {"text": "Share the thing between people."})["id"]
        assert call(client, f"requests/{id}/work", {"situation": one})["report"]["state"] == "waiting"


def test_the_form_says_what_does_not_fit(client):
    id = post(client, "requests", {"text": "Share the key."})["id"]
    for change, word in ((dict(facts=[dict(name="has", of=["person", "door"])]), "door"), (dict(able=["wants"]), "wants"), (dict(things=KEY["things"] * 2), "own name"),
                         (dict(facts=[dict(name="has", of=["person", "person"])]), "twice"), (dict(name="x", things=[dict(name="!!", count=1)]), "Start it with a letter")):
        assert word in call(client, f"requests/{id}/work", {"situation": KEY | change}, 422)["detail"]
    call(client, f"requests/{id}/work", {}, 422)


def test_the_reminder_sleeps_until_something_is_due_and_wakes_when_told(client, monkeypatch):
    from bridge import use
    looks, soon = [], use.datetime.now(use.timezone.utc) + use.timedelta(days=1)
    found = [dict(ask=[], next=None), dict(ask=[], next=soon), dict(ask=[dict(result="a")], next=None)]
    seen = [use.threading.Event() for _ in found]

    def look():
        looks.append(1)
        n = len(looks) - 1
        seen[n].set()
        if n == 1:
            raise OSError("the disk is busy")                         # nothing is lost, and it goes on
        return found[n]
    monkeypatch.setattr(use, "look", look)
    r = use.Reminder()
    r.start()
    assert seen[0].wait(5)
    use.time.sleep(.2)
    assert len(looks) == 1                                            # nothing due, nothing said: it sleeps
    r.ring()
    assert seen[1].wait(5)
    use.time.sleep(.2)
    r.ring()
    assert seen[2].wait(5)
    use.time.sleep(.2)
    assert r.found["ask"] == [dict(result="a")]
    r.stop()
    assert not r._thread.is_alive()


def test_the_running_workspace_asks_by_itself(client, monkeypatch):
    id = post(client, "requests", {"text": "Make the lamps work."})["id"]
    call(client, f"requests/{id}/work", {"description": LAMP})
    call(client, f"requests/{id}/accept", {})
    with client:                                                      # as when the server runs
        sent = call(client, f"requests/{id}/send", {"after": 1 / 86400})
        for _ in range(100):
            due = client.get("/api/use/due").json()
            if due["ask"]:
                break
            time.sleep(.1)
    assert [(q["result"], q["title"]) for q in due["ask"]] == [(sent["result"], "Make the lamps work.")]


def test_what_is_not_there_says_no_more_than_that(client):
    assert client.get("/api/use/requests/request:7").status_code == 404
    id = post(client, "requests", {"text": "Make the lamps work."})["id"]
    call(client, f"requests/{id}/report", {"result": "none", "worked": "yes"}, 404)
    call(client, f"requests/{id}/report", {"result": "none", "worked": "perhaps"}, 422)
