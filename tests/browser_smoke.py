"""Optional browser test; requires Playwright and a Chromium executable."""
import os
from pathlib import Path
import tempfile
import subprocess
import time
import urllib.request
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with tempfile.TemporaryDirectory() as temp:
    env = {**os.environ, "RESERVE_SQLITE_PATH": str(Path(temp) / "smoke.sqlite3"),
           "RESERVE_DATABASE_URL": ""}
    server = subprocess.Popen(
        ["python3","-m","uvicorn","server.app:app","--host","127.0.0.1","--port","8794"],
        cwd=root, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for i in range(50):
            try:
                urllib.request.urlopen("http://127.0.0.1:8794/api/v1/health",timeout=1).close()
                break
            except OSError:
                time.sleep(.1)
        else:
            raise RuntimeError("Demo server unavailable")
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM_PATH","/usr/bin/chromium"),
                args=["--no-sandbox"])
            for width,height in [(1280,900),(390,844)]:
                page=browser.new_page(viewport={"width":width,"height":height},is_mobile=width<500,has_touch=width<500)
                js_errors=[]
                page.on("pageerror",lambda e:js_errors.append(str(e)))
                page.goto("http://127.0.0.1:8794/")
                page.get_by_text("Exemple chargé.",exact=True).wait_for()
                page.get_by_role("button",name="Calculer mon plan").click()
                page.get_by_text("Calcul terminé.",exact=True).wait_for()
                assert "19,50" in page.locator("#summary").inner_text()
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.screenshot(path=f"/tmp/reserve-{width}.png",full_page=True)
                page.get_by_role("button",name="Enregistrer une copie").click()
                page.get_by_text("Copie enregistrée.",exact=True).wait_for()
                page.get_by_role("button",name="Entretien du foyer",exact=True).first.click()
                page.get_by_text("Scénario chargé.",exact=True).wait_for()
                page.get_by_label("Budget initial (€)").fill("0")
                page.get_by_role("button",name="Calculer mon plan").click()
                page.get_by_text("Calcul terminé.",exact=True).wait_for()
                assert "Aucun plan réalisable" in page.locator("#summary").inner_text()
                page.get_by_role("button", name="Exemple avec promotion").click()
                page.get_by_text("Exemple promotion chargé.", exact=True).wait_for()
                page.get_by_role("button", name="Calculer mon plan").click()
                page.get_by_text("Calcul terminé.", exact=True).wait_for()
                assert "4,50" in page.locator("#summary").inner_text()
                assert "04/01/2027" in page.locator("#periods").inner_text()
                page.get_by_role("button", name="Garder comme référence").click()
                assert "Écart de coût simulé" in page.locator("#comparison").inner_text()
                with page.expect_download() as download:
                    page.get_by_role("button", name="Exporter le plan JSON").click()
                assert download.value.suggested_filename == "reserve-plan.json"
                page.get_by_label("Stock minimum final").fill("0")
                assert page.locator("#results").is_hidden()
                page.get_by_role("button", name="Calculer mon plan").click()
                page.get_by_text("Calcul terminé.", exact=True).wait_for()
                assert "2,50" in page.locator("#summary").inner_text()
                assert "Comparaison impossible" in page.locator("#comparison").inner_text()
                assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth")
                page.screenshot(path=f"/tmp/reserve-promotion-{width}.png", full_page=True)
                assert not js_errors, js_errors
                page.close()
            browser.close()
        print("PASS Chromium desktop 1280x900 et mobile simulé 390x844 : calcul, sauvegarde, chargement, impossibilité, largeur, erreurs JS.")
    finally:
        server.terminate()
        server.wait(timeout=10)
