"""Disposable localhost-only Compose smoke test (not part of unittest discovery)."""

import json
from pathlib import Path
import subprocess
import time
from urllib.request import Request, urlopen

BASE = "http://127.0.0.1:8000"


def request(path, method = "GET", body = None):
    data = json.dumps(body).encode() if body is not None else None
    message = Request(BASE + path, data = data, method = method, headers = {"Content-Type": "application/json"})

    with urlopen(message, timeout = 15) as response:
        raw = response.read()
        return response.status, json.loads(raw) if raw else None


def wait_ready():
    deadline = time.monotonic() + 120

    while time.monotonic() < deadline:
        try:
            if request("/api/v1/ready") == (200, {"status": "ready"}):
                return
        except OSError:
            pass
        time.sleep(2)

    raise RuntimeError("Compose API did not become ready")


def main():
    wait_ready()
    version = request("/api/v1/health")[1]["version"]
    assert version == "0.4.0", version
    example = json.loads(Path("examples/household.json").read_text())
    assert request("/api/v1/plan", "POST", example)[1]["total_cost_cents"] == 1950
    status, saved = request("/api/v1/scenarios", "POST", example)
    assert status == 201
    route = "/api/v1/scenarios/" + saved["id"]

    try:
        assert request(route) == (200, example)
        subprocess.run(["docker", "compose", "restart", "app"], check = True, timeout = 60)
        wait_ready()
        assert request(route) == (200, example)
    finally:
        assert request(route, "DELETE")[0] == 204

    print("Compose API and restart persistence verified.")


if __name__ == "__main__":
    main()
