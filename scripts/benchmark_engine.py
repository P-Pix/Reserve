"""Reproducible wall-clock benchmark; optional independent SciPy MILP check."""

import argparse
import json
from pathlib import Path
import statistics
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from server.models import Scenario
from server.planning import serialize


def make_scenario(periods, capacity=6, dated=False):
    data = {
        "name": f"Benchmark {periods} periods",
        "initial_cash_cents": 800,
        "credits_cents": [0] + [350] * (periods - 1),
        "items": [
            {
                "name": f"Product {index + 1}",
                "unit": "u",
                "initial_stock": 1,
                "capacity": capacity,
                "demand": [1 + (index + period) % 2 for period in range(periods)],
                "packs": [
                    {"quantity": 1, "price_cents": 90 + index * 10},
                    {"quantity": 2, "price_cents": 155 + index * 20},
                    {"quantity": 3, "price_cents": 205 + index * 20}
                ]
            }
            for index in range(3)
        ]
    }

    if dated:
        for item in data["items"]:
            item["minimum_final_stock"] = 1
            item["packs"][2]["period_prices_cents"] = [
                None if period % 3 == 0 else 175 if period % 3 == 1 else 250
                for period in range(periods)
            ]

    return Scenario.model_validate(data)


def serialize_legacy(scenario):
    lines = [
        f"R1 {len(scenario.credits_cents)} {len(scenario.items)} {scenario.initial_cash_cents}",
        " ".join(map(str, scenario.credits_cents))
    ]

    for item in scenario.items:
        lines.append(f"{item.initial_stock} {item.capacity} {len(item.packs)}")
        lines.extend(f"{pack.quantity} {pack.price_cents}" for pack in item.packs)
        lines.append(" ".join(map(str, item.demand)))

    return "\n".join(lines) + "\n"


def measure(engine, payload, repetitions):
    timings = []
    results = []

    for _ in range(repetitions):
        start = time.perf_counter()
        process = subprocess.run(
            [str(engine)], input=payload, text=True, capture_output=True,
            check=True, timeout=8
        )
        timings.append((time.perf_counter() - start) * 1000)
        results.append(json.loads(process.stdout))

    assert all(result == results[0] for result in results)

    return results[0], statistics.median(timings)


def price_at(pack, period):
    return pack.price_cents if pack.period_prices_cents is None else pack.period_prices_cents[period]


def independent_milp(scenario):
    """Formulate cumulative integer constraints without calling the C++ algorithm."""
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp

    periods = len(scenario.credits_cents)
    variables = [
        (period, item_index, pack)
        for period in range(periods)
        for item_index, item in enumerate(scenario.items)
        for pack in item.packs
    ]
    prices = np.array([price_at(pack, period) or 0 for period, _, pack in variables])
    maximum = np.array([
        scenario.items[item_index].capacity // pack.quantity if price_at(pack, period) is not None else 0
        for period, item_index, pack in variables
    ])
    rows, lower, upper = [], [], []

    for period in range(periods):
        funds = scenario.initial_cash_cents + sum(scenario.credits_cents[:period + 1])
        rows.append([price if date <= period else 0 for price, (date, _, _) in zip(prices, variables)])
        lower.append(-np.inf)
        upper.append(funds)

        for index, item in enumerate(scenario.items):
            rows.append([
                pack.quantity if date <= period and item_index == index else 0
                for date, item_index, pack in variables
            ])
            reserve = item.minimum_final_stock if period == periods - 1 else 0
            lower.append(sum(item.demand[:period + 1]) + reserve - item.initial_stock)
            upper.append(item.capacity + sum(item.demand[:period]) - item.initial_stock)

    matrix = np.array(rows)
    start = time.perf_counter()
    result = milp(
        prices, integrality=np.ones(len(variables)),
        bounds=Bounds(np.zeros(len(variables)), maximum),
        constraints=LinearConstraint(matrix, lower, upper),
        options={"time_limit": 8, "mip_rel_gap": 0.0}
    )
    elapsed = (time.perf_counter() - start) * 1000

    if result.status == 2:
        return "infeasible", None, elapsed

    if result.status != 0:
        return "limit", None, elapsed

    counts = np.rint(result.x).astype(int)
    assert np.max(np.abs(counts - result.x)) < 1e-5
    assert np.all(counts >= 0) and np.all(counts <= maximum)
    totals = matrix @ counts
    assert np.all(totals >= lower) and np.all(totals <= upper)

    return "optimal", int(prices @ counts), elapsed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, help="Original V0.2 executable (optional)")
    parser.add_argument("--engine", type=Path, default=ROOT / "build/reserve-engine")
    parser.add_argument("--repetitions", type=int, default=5)
    parser.add_argument("--milp", action="store_true", help="Require optional SciPy comparison")
    args = parser.parse_args()

    if args.repetitions < 1:
        parser.error("--repetitions must be positive")

    print("Median subprocess wall time, includes startup. No production latency guarantee.")

    for periods, capacity, dated in [(3, 6, False), (6, 6, False), (14, 6, False), (6, 12, False), (6, 6, True)]:
        scenario = make_scenario(periods, capacity, dated)
        result, elapsed = measure(args.engine.resolve(), serialize(scenario), args.repetitions)
        status = result["status"]
        cost = result["total_cost_cents"]
        print(f"periods={periods}, capacity={capacity}, dated={dated}: V0.3 {status}, cost={cost}, {elapsed:.2f} ms")

        if args.baseline and not dated:
            baseline, before = measure(args.baseline.resolve(), serialize_legacy(scenario), args.repetitions)
            print(f"  V0.2 {baseline['status']}, cost={baseline['total_cost_cents']}, {before:.2f} ms")

            if baseline["status"] == "optimal" and status == "optimal":
                assert baseline["total_cost_cents"] == cost

        if args.milp:
            reference_status, reference_cost, reference_time = independent_milp(scenario)
            print(f"  SciPy MILP {reference_status}, cost={reference_cost}, {reference_time:.2f} ms")

            if status != "limit" and reference_status != "limit":
                assert (status, cost) == (reference_status, reference_cost)


if __name__ == "__main__":
    main()
