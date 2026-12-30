"""Invoke the native engine using a small versioned integer protocol."""

import json
import os
from pathlib import Path
import subprocess
from threading import BoundedSemaphore
from .models import Scenario

ROOT = Path(__file__).resolve().parents[1]
SLOTS = BoundedSemaphore(2)


class EngineError(RuntimeError):
    pass


def serialize(scenario: Scenario) -> str:
    lines = [
        f"R1 {len(scenario.credits_cents)} {len(scenario.items)} {scenario.initial_cash_cents}",
        " ".join(map(str, scenario.credits_cents)),
    ]
    for item in scenario.items:
        lines.append(f"{item.initial_stock} {item.capacity} {len(item.packs)}")
        lines.extend(f"{p.quantity} {p.price_cents}" for p in item.packs)
        lines.append(" ".join(map(str, item.demand)))
    return "\n".join(lines) + "\n"


def calculate(scenario: Scenario) -> dict:
    engine = os.environ.get("RESERVE_ENGINE", str(ROOT / "build/reserve-engine"))
    if not SLOTS.acquire(blocking=False):
        raise EngineError("Calculateur occupé, réessayez.")
    try:
        try:
            run = subprocess.run(
                [engine], input=serialize(scenario), text=True, capture_output=True,
                timeout=8, check=True,
            )
            result = json.loads(run.stdout)
        except subprocess.TimeoutExpired:
            return {"status": "limit", "failed_period": None,
                    "total_cost_cents": None, "periods": []}
        except (OSError, subprocess.CalledProcessError, ValueError) as exc:
            raise EngineError("Calculateur indisponible.") from exc
        return result
    finally:
        SLOTS.release()
