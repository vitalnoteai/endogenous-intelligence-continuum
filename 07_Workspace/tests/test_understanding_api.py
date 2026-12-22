"""The request and settings pages' own interface: it hands everything to EIC's mind and lets nothing else in."""
import json

from fastapi.testclient import TestClient
import pytest

from signed_in import signed


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("EIC_STATE_DIR", str(tmp_path))
    from bridge import server
    return signed(TestClient(server.app, base_url="http://127.0.0.1:8714"))


def post(client, path, body, code=200):
    r = client.post("/api/understanding/" + path, json=body)
    assert r.status_code == code, r.text
    return r.json()


def test_a_request_is_understood_corrected_rehearsed_and_learned_from(client):
    v = post(client, "requests", {"text": "Write a leaflet for my patients by March 3, because many of them skip the last dose."})
    at = f"requests/{v['id']}/"
    got = {e["id"]: e for e in v["understood"]}
    assert got["receiver"]["says"] == "my patients" and got["receiver"]["how"] == "implied"      # "for" may also mean in honor of: a eulogy for my father
    v = post(client, at + "correct", {"id": "outcome", "value": "explain"})
    assert {e["id"]: e["how"] for e in v["understood"]}["outcome"] == "direct"
    v = post(client, at + "dimension", {"name": "Trust", "matters": True})
    assert v["reality"]["looked"][0]["name"] == "Trust"
    assert post(client, at + "rehearse", {"text": "Finish the whole box."})["review"]["ease"]["words"] == 4
    assert post(client, at + "outcome", {"worked": "no", "note": "The letters were too small", "think": "The printer was wrong"})["believed"] == "The printer was wrong"
    assert client.get("/api/understanding/settings").json()["learned"]["went_wrong"] == ["The letters were too small"]
    assert "my patients" in client.get("/api/understanding/" + at + "brief").json()["text"]
    assert post(client, "settings/forget", {})["learned"]["went_wrong"] == []


def test_settings_hold_for_every_request_and_are_refused_when_they_do_not_fit(client):
    assert post(client, "settings", {"id": "language", "value": "Welsh"})["answers"] == {"language": "Welsh"}
    v = post(client, "requests", {"text": "Write a poem about snow."})
    assert {e["id"]: e["how"] for e in v["understood"]}["language"] == "permanent settings"
    assert "Choose" in post(client, "settings", {"id": "tone", "value": "shouting"}, 422)["detail"]
    assert post(client, "settings", {"id": "language", "value": None})["answers"] == {}


def test_eic_works_on_an_attached_system_for_the_request(client):
    lamp = dict(name="lamp", kinds=dict(lamp=2), stores=[dict(name="lit", index=["lamp"], value="bool", held=0)],
                moves=[dict(name="light", params=dict(a="lamp"), by=["a"], needs=["not lit[a]"], sets={"lit[a]": "True"})],
                limits=[dict(name="nothing odd", params=dict(a="lamp"), holds="lit[a] or not lit[a]")],
                purposes=[dict(name="it can be lit", each=dict(a="lamp"), reach="lit[a]")])
    v = post(client, "requests", {"text": "Make the lamps work."})
    r = client.post(f"/api/use/requests/{v['id']}/work", json={"description": lamp})
    assert r.json()["report"]["state"] == "waiting"
    assert client.post(f"/api/use/requests/{v['id']}/work", json={"description": {"name": "x"}}).status_code == 422


def test_what_is_unknown_or_foreign_is_turned_away(client):
    post(client, "requests/request:9/confirm", {}, 422)
    post(client, "requests/setup/correct", {"id": "want", "value": "x"}, 422)
    post(client, "requests", {"text": ""}, 422)
    assert client.post("/api/understanding/settings", json={"id": "tone", "value": "warm"}, headers={"origin": "http://evil.example"}).status_code == 403


def test_the_page_runs_no_code_of_its_own_in_the_document(client):
    page = client.get("/ask")
    assert page.status_code == 200 and "script-src" not in page.headers["content-security-policy"]
    assert "<script>" not in page.text and "onclick" not in page.text
    json.dumps(client.get("/api/understanding/questions").json())
