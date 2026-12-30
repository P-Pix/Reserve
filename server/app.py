"""Local demonstration API. Do not expose it on the public Internet."""

from contextlib import asynccontextmanager
from datetime import datetime, timezone
from pathlib import Path
from uuid import UUID, uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from .models import Scenario
from .planning import EngineError, calculate
from .storage import Store, StorageUnavailable

ROOT = Path(__file__).resolve().parents[1]


def create_app(store=None):
    database = store or Store()

    @asynccontextmanager
    async def lifespan(_app):
        database.initialize()
        yield

    app = FastAPI(title="Réserve - local prototype", version="0.4.0", lifespan=lifespan)

    @app.middleware("http")
    async def local_headers(request: Request, call_next):
        # Single installation: policy is defense-in-depth, not authentication.
        if request.method in {"POST", "DELETE"}:
            origin = request.headers.get("origin")
            expected = f"{request.url.scheme}://{request.headers.get('host')}"
            if origin and origin != expected:
                return JSONResponse({"detail": "Origine non autorisée"}, status_code=403)
        if request.method == "POST":
            try:
                length = int(request.headers.get("content-length", "-1"))
            except ValueError:
                length = -1
            if length < 0 or length > 64_000:
                return JSONResponse({"detail": "Taille de requête non autorisée"}, status_code=413)
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Frame-Options"] = "DENY"
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(StorageUnavailable)
    async def storage_unavailable(_request: Request, _error: StorageUnavailable):
        return JSONResponse(
            {"detail": "Base de données indisponible"},
            status_code = 503,
            headers = {"Cache-Control": "no-store"}
        )

    @app.get("/api/v1/ready", responses = {503: {"description": "Database unavailable"}})
    def ready():
        database.check_ready()
        return {"status": "ready"}

    @app.get("/api/v1/health")
    def health():
        return {"status": "ok", "version": "0.4.0", "mode": "local-demo"}

    @app.post("/api/v1/plan")
    def plan(scenario: Scenario):
        try:
            return calculate(scenario)
        except EngineError as exc:
            raise HTTPException(503, str(exc)) from exc

    @app.get("/api/v1/scenarios")
    def list_scenarios():
        return database.list()

    @app.post("/api/v1/scenarios", status_code=201)
    def save_scenario(scenario: Scenario):
        scenario_id = str(uuid4())
        database.save(scenario_id, scenario.name, scenario.model_dump(exclude_unset=True),
                      datetime.now(timezone.utc).isoformat())
        return {"id": scenario_id}

    @app.get("/api/v1/scenarios/{scenario_id}")
    def get_scenario(scenario_id: UUID):
        value = database.get(str(scenario_id))
        if value is None:
            raise HTTPException(404, "Scénario introuvable")
        return value

    @app.delete("/api/v1/scenarios/{scenario_id}", status_code=204)
    def delete_scenario(scenario_id: UUID):
        if not database.delete(str(scenario_id)):
            raise HTTPException(404, "Scénario introuvable")

    app.mount("/", StaticFiles(directory=ROOT / "web", html=True), name="web")
    return app


app = create_app()
