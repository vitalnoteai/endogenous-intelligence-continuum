"""Loopback-only interface to the workspace registry for a single user."""
from contextlib import asynccontextmanager
from pathlib import Path
from threading import Thread

from anyio import to_thread
from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.trustedhost import TrustedHostMiddleware

from .registry import OPEN_CALLS, SKILLS, catalog, execute
from .continuum import control
from .eic import pathway

ROOT = Path(__file__).resolve().parents[1]


@asynccontextmanager
async def many_may_wait(_):
    """A call for an answer spends its time waiting. Many may do so at once without holding up a stop, a report or an answer that is ready."""
    to_thread.current_default_thread_limiter().total_tokens = OPEN_CALLS
    Thread(target=pathway.resume, daemon=True, name="eic-resume").start()
    yield


app = FastAPI(title="EIC skills", version="0.1.0", docs_url=None, redoc_url=None, lifespan=many_may_wait)
app.add_middleware(TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost"])


@app.middleware("http")
async def local_only(request: Request, call_next):
    origin = request.headers.get("origin")
    if origin and origin != "http://" + request.headers.get("host", ""):
        return JSONResponse({"detail": "Use the local workspace origin."}, 403)
    if request.method == "POST":
        size = request.headers.get("content-length", "")
        most = 40 if request.url.path == "/api/skills/eic.request" else 4       # files that a piece of work starts from come with the request
        if not size.isdigit() or len(size) > 8 or int(size) > most * 1_000_000:
            return JSONResponse({"detail": f"Use a payload up to {most} MB."}, 413)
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


@app.get("/api/work/{project}/{key}/{name:path}", include_in_schema=False)
def piece(project: str, key: str, name: str):
    """One file that EIC made for a request. It is only ever saved, never shown as a page of this address."""
    found = pathway.piece(project, key, name)
    if not found:
        raise HTTPException(404, "There is no such file.")
    return FileResponse(found, media_type="application/octet-stream", filename=found.name)


@app.get("/", include_in_schema=False)
def workspace():
    return FileResponse(ROOT / "live/index.html")


for folder in ("live", "brand", "preview"):
    app.mount("/" + folder, StaticFiles(directory=ROOT / folder, html=True), name=folder)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8714, access_log=False, proxy_headers=False, timeout_graceful_shutdown=2)
