"""Nothing in the workspace answers a browser or a program that the owner did not let in."""
import time

from fastapi.testclient import TestClient
import pytest

from signed_in import signed


@pytest.fixture
def client(tmp_path, monkeypatch):
    monkeypatch.setenv("EIC_STATE_DIR", str(tmp_path))
    from bridge import server
    return TestClient(server.app, base_url="http://127.0.0.1:8714", follow_redirects=False)


def test_every_page_and_every_call_is_shut_to_a_stranger(client):
    from bridge import server
    routes = [*server.app.routes, *server.use.routes, *server.understanding.routes]
    paths = {r.path for r in routes if hasattr(r, "path")} - {"/open/{word}"}
    assert {"/", "/ask", "/openapi.json", "/api/skills/eic.learn", "/api/use/requests/{id}/send", "/api/understanding/settings"} <= paths
    for path in paths | {"/live/ask.js", "/live/use.js", "/brand/eic-vector-cut.svg", "/preview/index.html", "/not/there", "/api/not/there"}:
        at = path.replace("{id}", "request:1").replace("{key}", "x").replace("{result}", "x")
        for method in ("GET", "POST", "PUT", "DELETE", "HEAD", "OPTIONS"):
            r = client.request(method, at, **(dict(json={}) if method in ("POST", "PUT") else {}))
            assert r.status_code == 401, (method, at)
    assert client.get("/api/skills").content == client.get("/api/not/there").content
    assert client.get("/ask").content == client.get("/not/there").content


def test_a_link_works_once_and_signs_one_browser_in(client):
    from bridge import door
    link = door.link("")
    r = client.get(link)
    assert (r.status_code, r.headers["location"]) == (303, "/ask")
    cookie = r.headers["set-cookie"].lower()
    assert "httponly" in cookie and "samesite=lax" in cookie
    assert client.get("/ask").status_code == 200 and client.get("/api/skills").status_code == 200
    assert client.get(link).status_code == 303                       # going back in the browser that is in does no harm
    client.cookies.clear()
    assert client.get(link).status_code == 401
    assert client.get(door.link("", to="")).headers["location"] == "/"


def test_a_pass_that_is_old_changed_or_of_another_kind_opens_nothing(client, monkeypatch):
    from bridge import door
    word, link = door.give(door.PASS), door.give(door.LINK)
    wrong = [word[:-1] + ("0" if word[-1] != "0" else "1"), "9" + word, link, "", "é", "a.b.c", word + "\n"]
    for w in wrong:
        assert not door.good(door.PASS, w), w
    assert client.get("/open/" + word).status_code == 401
    assert client.get("/api/skills", headers={"Authorization": "Bearer " + word}).status_code == 200
    assert client.get("/api/skills", headers={"Authorization": word}).status_code == 401
    now = time.time()
    monkeypatch.setattr(door.time, "time", lambda: now + 31 * 86400)
    assert not door.good(door.PASS, word)


def test_another_site_cannot_use_the_browser_that_is_in(client):
    signed(client)
    assert client.post("/api/use/wake", json={}, headers={"Origin": "http://example.com"}).status_code == 403
    assert client.post("/api/use/wake", json={}).status_code == 200


def test_another_key_opens_nothing_and_the_key_is_the_owners_alone(client, tmp_path, monkeypatch):
    from bridge import door
    word = door.give(door.PASS)
    assert (tmp_path / "understanding/owner.key").stat().st_mode & 0o77 == 0
    assert door.key() == door.key() and len(door.key()) == 32
    monkeypatch.setenv("EIC_STATE_DIR", str(tmp_path / "other"))
    assert not door.good(door.PASS, word)
