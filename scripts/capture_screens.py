"""Régénère les captures d'écran du tableau de bord utilisées par le rapport PDF (report/captures).

Outil de développement facultatif : il nécessite Playwright (`pip install playwright` puis
`python -m playwright install chromium`) et une application déjà lancée en local :

    streamlit run app.py --server.port 8501 --server.headless true
    python scripts/capture_screens.py [URL_DE_BASE] [noms...]   # défaut : http://localhost:8501, toutes

Les captures sont faites en thème clair, sauf `cap_sombre.png` (illustration du thème sombre) ;
elles ne modifient aucune donnée.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "report" / "captures"

# nom, chemin de la page, largeur, hauteur, actions
SHOTS = [
    ("cap_accueil", "", 1440, 1250, []),
    ("cap_offre", "offre-technique", 1440, 1350, []),
    ("cap_superieur_etab", "enseignement-superieur", 1440, 1450, []),
    ("cap_financement", "financement", 1440, 1400, []),
    ("cap_insertion", "insertion", 1440, 1300, []),
    ("cap_adequation", "adequation", 1440, 2150, []),
    ("cap_filtres", "offre-technique", 1440, 900, [("button", "Filtres")]),
    ("cap_details", "", 1440, 900, [("css", ".st-key-banner button")]),
    ("cap_sombre", "adequation", 1440, 900, [("css", ".st-key-btn_theme button"), ("scroll", 1100)]),
    ("cap_mobile", "", 390, 844, []),
]


def main(base: str) -> None:
    from playwright.sync_api import sync_playwright

    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        only = set(sys.argv[2:])
        for name, path, w, h, actions in SHOTS:
            if only and name not in only:
                continue
            page = browser.new_page(viewport={"width": w, "height": h})
            page.goto(f"{base.rstrip('/')}/{path}", wait_until="networkidle")

            def idle(timeout: int = 60000) -> None:
                page.wait_for_timeout(1200)
                end = page.evaluate("Date.now()") + timeout
                calm = 0
                while page.evaluate("Date.now()") < end:
                    busy = page.evaluate("!!document.querySelector('[data-testid=stStatusWidget]') || !!document.querySelector('.stSpinner')")
                    calm = 0 if busy else calm + 1
                    if calm >= 4:
                        break
                    page.wait_for_timeout(400)
                page.wait_for_timeout(1500)

            idle()
            for kind, arg in actions:
                if kind == "button":
                    page.get_by_role("button", name=arg).first.click(); idle()
                elif kind == "css":
                    page.locator(arg).first.click(); idle()
                elif kind == "text":
                    page.get_by_text(arg, exact=False).first.click(); idle()
                elif kind == "scroll":
                    page.mouse.move(w * 0.6, h * 0.5); page.mouse.wheel(0, int(arg)); page.wait_for_timeout(1500)
            page.mouse.move(2, h - 2); page.wait_for_timeout(600)   # pas d'infobulle de survol sur la capture
            if page.get_by_text("Page not found").count():
                raise SystemExit(f"Page introuvable : {path}")
            if page.locator('[data-testid="stException"]').count():
                raise SystemExit(f"Exception affichée sur la page {path} : capture interrompue")
            page.screenshot(path=str(OUT / f"{name}.png"))
            page.close()
            print("capture :", name)
        browser.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8501")
