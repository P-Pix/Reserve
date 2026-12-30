import itertools
import json
from pathlib import Path
import random
import subprocess
import unittest

from server.models import Scenario
from server.planning import calculate

ROOT = Path(__file__).resolve().parents[1]


def fixture(cash=200, credits=(0, 400), demands=(2, 2)):
    return Scenario.model_validate({
        "name": "Test", "initial_cash_cents": cash, "credits_cents": credits_as_list(credits),
        "items": [{"name": "A", "unit": "u", "initial_stock": 0, "capacity": 4,
                   "demand": list(demands), "packs": [{"quantity": 2, "price_cents": 200},
                                                     {"quantity": 4, "price_cents": 300}]}],
    })


def credits_as_list(credits):
    return list(credits)


def brute_force(scenario):
    """Independent exhaustive oracle, intentionally only tiny problems."""
    states = {(tuple(item.initial_stock for item in scenario.items), 0)}
    funds = scenario.initial_cash_cents
    for p, credit in enumerate(scenario.credits_cents):
        funds += credit
        following = set()
        for stock, spent in states:
            all_options = []
            for item in scenario.items:
                all_options.append(list(itertools.product(*[
                    range(item.capacity // pack.quantity + 1) for pack in item.packs
                ])))
            for cart in itertools.product(*all_options):
                new_stock, new_spent = [], spent
                for i, counts in enumerate(cart):
                    item = scenario.items[i]
                    before = stock[i] + sum(n * pack.quantity for n, pack in zip(counts, item.packs))
                    new_spent += sum(n * pack.price_cents for n, pack in zip(counts, item.packs))
                    if before > item.capacity or before < item.demand[p]:
                        break
                    new_stock.append(before - item.demand[p])
                if len(new_stock) == len(scenario.items) and new_spent <= funds:
                    following.add((tuple(new_stock), new_spent))
        states = following
    return min((spent for _, spent in states), default=None)


class PlannerTests(unittest.TestCase):
    def assert_plan(self, scenario, result):
        self.assertEqual(result["status"], "optimal")
        funds = scenario.initial_cash_cents
        stock = [item.initial_stock for item in scenario.items]
        total = 0
        self.assertEqual(len(result["periods"]), len(scenario.credits_cents))
        for p, period in enumerate(result["periods"]):
            funds += scenario.credits_cents[p]
            cost = 0
            for i, item in enumerate(scenario.items):
                counts = period["purchases"][i]
                self.assertEqual(len(counts), len(item.packs))
                self.assertTrue(all(n >= 0 for n in counts))
                stock[i] += sum(n * pack.quantity for n, pack in zip(counts, item.packs))
                self.assertLessEqual(stock[i], item.capacity)
                stock[i] -= item.demand[p]
                self.assertGreaterEqual(stock[i], 0)
                cost += sum(n * pack.price_cents for n, pack in zip(counts, item.packs))
            funds -= cost
            total += cost
            self.assertGreaterEqual(funds, 0)
            self.assertEqual(period["cost_cents"], cost)
            self.assertEqual(period["cash_cents"], funds)
            self.assertEqual(period["stock"], stock)
        self.assertEqual(total, result["total_cost_cents"])

    def test_credit_not_spent_early(self):
        scenario = fixture()
        result = calculate(scenario)
        self.assert_plan(scenario, result)
        self.assertEqual(result["total_cost_cents"], 400)
        self.assertEqual(result["periods"][0]["cash_cents"], 0)

    def test_bulk_when_affordable(self):
        scenario = fixture(cash=300)
        result = calculate(scenario)
        self.assert_plan(scenario, result)
        self.assertEqual(result["total_cost_cents"], 300)

    def test_infeasible_without_reducing_need(self):
        result = calculate(fixture(cash=199))
        self.assertEqual(result["status"], "infeasible")
        self.assertEqual(result["failed_period"], 1)
        self.assertIsNone(result["total_cost_cents"])
        self.assertEqual(result["periods"], [])

    def test_no_demand(self):
        scenario = fixture(cash=0, credits=(0, 0), demands=(0, 0))
        result = calculate(scenario)
        self.assert_plan(scenario, result)
        self.assertEqual(result["total_cost_cents"], 0)

    def test_example(self):
        scenario = Scenario.model_validate_json((ROOT / "examples/household.json").read_text())
        result = calculate(scenario)
        self.assert_plan(scenario, result)
        self.assertEqual(result["total_cost_cents"], 1950)

    def test_small_random_models_against_oracle(self):
        rng = random.Random(971)
        for n in range(50):
            items = [{"name": f"I{i}", "unit": "u", "initial_stock": rng.randrange(3), "capacity": 3,
                      "demand": [rng.randrange(4), rng.randrange(4)],
                      "packs": [{"quantity": 1, "price_cents": rng.randrange(1, 5)},
                                {"quantity": 2, "price_cents": rng.randrange(1, 8)}]}
                     for i in range(2)]
            scenario = Scenario.model_validate({"name":"random", "initial_cash_cents":rng.randrange(12),
                "credits_cents":[rng.randrange(5),rng.randrange(10)], "items":items})
            with self.subTest(case=n):
                expected = brute_force(scenario)
                result = calculate(scenario)
                if expected is None:
                    self.assertEqual(result["status"], "infeasible")
                else:
                    self.assert_plan(scenario, result)
                    self.assertEqual(result["total_cost_cents"], expected)

    def test_three_and_four_products_against_oracle(self):
        rng = random.Random(2026)

        for count in (3, 4):
            for case in range(20):
                items = [
                    {
                        "name": f"Item {i}",
                        "unit": "u",
                        "initial_stock": rng.randrange(3),
                        "capacity": 2,
                        "demand": [rng.randrange(3) for _ in range(2)],
                        "packs": [
                            {"quantity": 1, "price_cents": rng.randrange(1, 5)},
                            {"quantity": 2, "price_cents": rng.randrange(1, 7)}
                        ]
                    }
                    for i in range(count)
                ]

                scenario = Scenario.model_validate({
                    "name": "Oracle",
                    "initial_cash_cents": rng.randrange(20),
                    "credits_cents": [0, rng.randrange(20)],
                    "items": items
                })

                with self.subTest(count = count, case = case):
                    expected = brute_force(scenario)
                    result = calculate(scenario)

                    if expected is None:
                        self.assertEqual(result["status"], "infeasible")
                    else:
                        self.assert_plan(scenario, result)
                        self.assertEqual(result["total_cost_cents"], expected)

    def test_complexity_limit_is_not_infeasibility(self):
        items = [{"name": f"I{i}", "unit":"u", "initial_stock":0, "capacity":60,
                  "demand":[0], "packs":[{"quantity":1,"price_cents":1}]} for i in range(6)]
        scenario = Scenario.model_validate({"name":"complex", "initial_cash_cents":1000000,
            "credits_cents":[0], "items":items})
        result = calculate(scenario)
        self.assertEqual(result["status"], "limit")
        self.assertIsNone(result["total_cost_cents"])

    def test_bad_native_input(self):
        output = subprocess.run([str(ROOT/"build/reserve-engine")], input="R1 999 1 0\n",
                                text=True,capture_output=True,check=False)
        self.assertEqual(output.returncode,2)
        self.assertEqual(json.loads(output.stdout)["status"],"invalid")
