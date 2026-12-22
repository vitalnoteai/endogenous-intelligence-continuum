"""Loopback-only interface to the workspace registry for a single user."""
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from . import door
from .registry import SKILLS, catalog, execute
from .continuum import control
from .understanding import router as understanding
from .use import reminder, router as use

ROOT = Path(__file__).resolve().parents[1]


@asynccontextmanager
async def running(app):
    """While the workspace runs, EIC wakes by itself when the outcome of a result falls due."""
    reminder.start()
    try:
        yield
    finally:
        reminder.stop()


app = FastAPI(title="EIC skills", version="0.1.0", docs_url=None, redoc_url=None, lifespan=running)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])


@app.middleware("http")
async def local_only(request: Request, call_next):
    origin = request.headers.get("origin")
    if origin and origin != "http://" + request.headers.get("host", ""):
        return JSONResponse({"detail": "Use the local workspace origin."}, 403)
    if not request.url.path.startswith("/open/") and not door.passed(request):
        return shut(request)
    if request.method == "POST":
        size = request.headers.get("content-length", "")
        if not size.isdigit() or len(size) > 8 or int(size) > 4_000_000:
            return JSONResponse({"detail": "Use a payload up to 4 MB."}, 413)
        if request.headers.get("content-type", "").split(";")[0] != "application/json":
            return JSONResponse({"detail": "Send JSON only."}, 415)
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Cache-Control"] = "no-store"
    policy = ("default-src 'self'; frame-ancestors 'none'; object-src 'none'; base-uri 'none'; "
              "img-src 'self' blob: data:; frame-src 'self' blob:; style-src 'self' 'unsafe-inline'")
    if request.url.path.startswith("/preview/"):
        policy += "; script-src 'self' 'unsafe-inline'"  # isolated legacy demonstration
    response.headers["Content-Security-Policy"] = policy
    return response


SHUT = "Open EIC with a new link from this computer."


def shut(request):
    """The same answer for every page and every call, whether it exists or not."""
    if request.url.path.startswith("/api/"):
        return JSONResponse({"detail": SHUT}, 401, {"Cache-Control": "no-store"})
    return HTMLResponse((ROOT / "live/shut.html").read_text(encoding="utf-8"), 401, {"Cache-Control": "no-store", "X-Content-Type-Options": "nosniff",
                        "Content-Security-Policy": "default-src 'none'; style-src 'unsafe-inline'; frame-ancestors 'none'"})


@app.get("/open/{word}", include_in_schema=False)
def enter(word: str, request: Request, all: bool = False):
    """The link the server made. It works once. A browser that is already in just goes on."""
    known = door.passed(request)
    if not known and not door.opened(word):
        return shut(request)
    answer = RedirectResponse("/" if all else "/ask", 303)
    if not known:
        answer.set_cookie(door.COOKIE, door.give(door.PASS), max_age=door.LASTS[door.PASS], httponly=True, samesite="lax")
    return answer


@app.exception_handler(RequestValidationError)
async def invalid_input(request, exc):
    first = exc.errors()[0]
    label = ".".join(str(x) for x in first["loc"][1:]) or "Input"
    return JSONResponse({"detail": f"{label}: {first['msg']}"}, 422)


@app.get("/api/skills")
def discover():
    return catalog()


@app.get("/api/practice/{key}", include_in_schema=False)
async def progress(key: str):
    return control.status(key)


@app.post("/api/practice/{key}/stop", include_in_schema=False)
async def stop(key: str):
    return control.status(key, stop=True)


def endpoint(skill):
    def call(payload: skill.inputs, request: Request) -> dict:
        try:
            allowed = request.headers.get("X-EIC-Destination") == skill.destination
            key = request.headers.get("X-EIC-Practice") if skill.name in {
                "eic.learn", "eic.experiment", "eic.develop", "eic.reason", "eic.induce", "eic.native",
                "eic.evolve", "eic.challenge", "eic.transfer", "eic.invent", "eic.pilots", "eic.successors",
                "eic.reassess"} else None
            with control.session(key):
                return execute(skill.name, payload.model_dump(), allow_public=allowed)
        except PermissionError as err:
            raise HTTPException(403, str(err)) from None
        except ValueError as err:
            raise HTTPException(422, str(err)) from None
        except Exception:
            raise HTTPException(500, "The skill did not finish. Check project memory for earlier commits.") from None
    return call


for skill in SKILLS.values():
    app.add_api_route(f"/api/skills/{skill.name}", endpoint(skill), methods=["POST"],
                      operation_id=skill.name, summary=skill.title, description=skill.description,
                      tags=[skill.capabilities[0]])


app.include_router(understanding)
app.include_router(use)


@app.get("/ask", include_in_schema=False)
def ask():
    return FileResponse(ROOT / "live/ask.html")


@app.get("/", include_in_schema=False)
def workspace():
    return FileResponse(ROOT / "live/index.html")


for folder in ("live", "brand", "preview"):
    app.mount("/" + folder, StaticFiles(directory=ROOT / folder, html=True), name=folder)


def main():
    """Start the workspace and open it in the browser. If it already runs, only a new link is made."""
    import socket
    import sys
    import threading
    import webbrowser

    import uvicorn
    with socket.socket() as probe:
        probe.settimeout(1)
        running_already = probe.connect_ex(("127.0.0.1", 8714)) == 0
    server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=8714, access_log=False, proxy_headers=False))

    def show():
        while not (running_already or server.started or server.should_exit):
            threading.Event().wait(.1)
        if not server.should_exit:
            address = door.link()
            print(f"\nOpen EIC here. The link works once, for ten minutes:\n{address}\nFor another link, run this command again.\n", flush=True)
            if "--quiet" not in sys.argv:
                webbrowser.open(address)
    if running_already:
        return show()
    threading.Thread(target=show, daemon=True).start()
    server.run()


if __name__ == "__main__":
    main()
