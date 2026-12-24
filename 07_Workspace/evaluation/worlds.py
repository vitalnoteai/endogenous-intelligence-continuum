"""Trial V6, first part: games that nobody explains (ARC-AGI-3), handed to EIC through its ordinary entry.

    python evaluation/worlds.py --half development --actions 1000 --out worlds.jsonl          (with the packages arc-agi 0.9.10 and arcengine 0.9.3)

Each game is offered at an address of its own that shows pictures and takes actions, and nothing else. EIC is asked in one sentence to
find out how it works and to finish it. The toolkit that comes with the games counts the actions and works out the score: for each
level the square of how few actions EIC needed beside a person, at most 1.15, later levels weighing more. A person who finishes a game
at the usual pace scores 100.

The games run on this machine, so their program text lies here too. EIC never reads it: all it gets is what the address shows.
The games were divided by chance before any was looked at: eight to build with, seventeen for the examination.
"""
import argparse
import json
import logging
import os
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

HALVES = {"development": "bp35 cd82 dc22 ka59 sk48 tn36 vc33 wa30".split(), "final": "ar25 cn04 ft09 g50t lf52 lp85 ls20 m0r0 r11l re86 s5i5 sb26 sc25 sp80 su15 tr87 tu93".split()}
ASKED = "Here is a world that nobody can explain to me. Find out how it works and finish it."


class Offered(BaseHTTPRequestHandler):
    """One game at one address."""
    game = None

    def do_POST(self):
        from arcengine import GameAction, GameState
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])) or b"{}")
        if self.path == "/again":
            f = self.game.reset()
        else:
            place = body.get("place")
            f = self.game.step(GameAction.from_id(body["action"]), data={"x": place[1], "y": place[0]} if place else {})
        reply = json.dumps({"pictures": [getattr(p, "tolist", lambda p=p: p)() for p in f.frame], "stages done": f.levels_completed, "over": f.state == GameState.GAME_OVER, "won": f.state == GameState.WIN, "actions": list(f.available_actions)}).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(reply)))
        self.end_headers()
        self.wfile.write(reply)

    def log_message(self, *_):
        pass


def ask(url, project, **more):
    call = urllib.request.Request(f"{url}/api/skills/eic.request", json.dumps({"project": project, **more}).encode(), {"Content-Type": "application/json"})
    with urllib.request.urlopen(call, timeout=330) as reply:
        return json.load(reply)["result"]["data"]


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--half", default="development")
    p.add_argument("--games", nargs="*")
    p.add_argument("--actions", type=int, default=1000)
    p.add_argument("--seconds", type=int, default=600)
    p.add_argument("--port", type=int, default=9100)
    p.add_argument("--url", default="http://127.0.0.1:8765")
    p.add_argument("--project", default="worlds")
    p.add_argument("--tell", action="store_true", help="report afterwards what became of it, as a person would")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    os.environ["MPLBACKEND"] = "Agg"
    logging.disable(logging.CRITICAL)
    import arc_agi
    arc, rows = arc_agi.Arcade(operation_mode=arc_agi.OperationMode.OFFLINE), []
    for i, name in enumerate(a.games or HALVES[a.half]):
        game = arc.make(name)
        server = ThreadingHTTPServer(("127.0.0.1", a.port + (HALVES["development"] + HALVES["final"]).index(name)), type("One", (Offered,), {"game": game}))
        Thread(target=server.serve_forever, daemon=True).start()
        began = time.time()
        view = ask(a.url, a.project, request=ASKED, data={"world": {"address": f"http://127.0.0.1:{server.server_address[1]}", "actions": a.actions}}, wait_seconds=min(280, a.seconds), within_seconds=a.seconds)
        while view["status"] == "open" and time.time() - began < a.seconds + 20:
            view = ask(a.url, a.project, regarding=view["id"], wait_seconds=min(280, max(1, a.seconds + 20 - (time.time() - began))))
        rows.append({"game": name, "seconds": round(time.time() - began, 1), "answer": view["answer"], "sure": view["confidence"], "status": view["status"], "request": view["id"]})
        server.shutdown()
        server.server_close()
        score = {e["id"].split("-")[0]: e for e in json.loads(arc.get_scorecard().model_dump_json())["environments"]}
        rows[-1].update({k: score[name][k] for k in ("score", "levels_completed", "actions", "level_count") if k in score.get(name, {})})
        if a.tell:
            ask(a.url, a.project, regarding=view["id"], outcome={"correct": "finished the whole world" in (view["answer"] or "")}, wait_seconds=0)
        Path(a.out).write_text("".join(json.dumps(r) + "\n" for r in rows))
        print(name, rows[-1].get("levels_completed"), "levels", rows[-1].get("actions"), "actions, score", round(rows[-1].get("score", 0), 2), rows[-1]["seconds"], "s |", (view["answer"] or "").split("\n")[0], flush=True)
    print("SCORE", round(arc.get_scorecard().score, 3))


if __name__ == "__main__":
    main()
