import json
from pathlib import Path
import tempfile
import unittest

from fastapi.testclient import TestClient
from server.app import create_app
from server.storage import Store


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "database.sqlite3"
        self.client = TestClient(create_app(Store(url="", sqlite_path=self.path)))
        self.client.__enter__()
        self.example = json.loads((Path(__file__).resolve().parents[1] / "examples/household.json").read_text())

    def tearDown(self):
        self.client.__exit__(None,None,None)
        self.tmp.cleanup()

    def test_health_static_shell_and_plan(self):
        self.assertEqual(self.client.get("/api/v1/health").json()["mode"], "local-demo")
        self.assertEqual(self.client.get("/").status_code, 200)
        response = self.client.post("/api/v1/plan", json=self.example)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["total_cost_cents"], 1950)
        self.assertEqual(response.headers["cache-control"], "no-store")

    def test_create_read_list_delete_persistence(self):
        result = self.client.post("/api/v1/scenarios", json=self.example)
        self.assertEqual(result.status_code,201)
        identifier = result.json()["id"]
        self.assertEqual(Store(url="",sqlite_path=self.path).get(identifier),self.example)
        self.assertEqual(self.client.get("/api/v1/scenarios").json()[0]["id"],identifier)
        self.assertEqual(self.client.get("/api/v1/scenarios/"+identifier).json(),self.example)
        self.assertEqual(self.client.delete("/api/v1/scenarios/"+identifier).status_code,204)
        self.assertEqual(self.client.get("/api/v1/scenarios/"+identifier).status_code,404)

    def test_reject_unknown_and_negative_values(self):
        self.example["initial_cash_cents"] = -1
        self.assertEqual(self.client.post("/api/v1/plan", json=self.example).status_code,422)
        self.example["initial_cash_cents"] = 1200
        self.example["unexpected"] = True
        self.assertEqual(self.client.post("/api/v1/plan", json=self.example).status_code,422)

    def test_reject_wrong_period_count(self):
        self.example["items"][0]["demand"] = [1]
        self.assertEqual(self.client.post("/api/v1/plan", json=self.example).status_code,422)

    def test_cross_origin_post_rejected(self):
        self.assertEqual(self.client.post("/api/v1/plan",json=self.example,
            headers={"Origin":"https://other.invalid"}).status_code,403)


    def test_dated_scenario_roundtrip(self):
        self.example["period_dates"] = ["2027-01-01", "2027-01-08", "2027-01-15", "2027-01-22"]
        self.example["items"][0]["minimum_final_stock"] = 2
        self.example["items"][0]["packs"][0]["period_prices_cents"] = [None, 100, 100, 100]

        response = self.client.post("/api/v1/scenarios", json=self.example)
        self.assertEqual(response.status_code, 201)
        identifier = response.json()["id"]
        self.assertEqual(self.client.get("/api/v1/scenarios/" + identifier).json(), self.example)
        self.assertEqual(self.client.post("/api/v1/plan", json=self.example).status_code, 200)

    def test_invalid_dates_and_schedules(self):
        import copy

        for dates in (["2027-02-30"] * 4, ["2027-01-01"] * 4, ["2027-01-01"],
                      ["2027-01-04", "2027-01-03", "2027-01-02", "2027-01-01"]):
            data = copy.deepcopy(self.example)
            data["period_dates"] = dates
            self.assertEqual(self.client.post("/api/v1/plan", json=data).status_code, 422)

        for schedule in ([100], [None, 0, 100, 100], [True, 100, 100, 100]):
            data = copy.deepcopy(self.example)
            data["items"][0]["packs"][0]["period_prices_cents"] = schedule
            self.assertEqual(self.client.post("/api/v1/plan", json=data).status_code, 422)

        data = copy.deepcopy(self.example)
        data["items"][0]["minimum_final_stock"] = 60
        self.assertEqual(self.client.post("/api/v1/plan", json=data).status_code, 422)
