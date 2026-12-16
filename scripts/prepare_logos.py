"""Prépare la vignette « deux logos » de la barre latérale, sans retoucher les emblèmes.

Usage :  python scripts/prepare_logos.py
Entrées : assets/logos/logo_men_entete.png, assets/logos/logo_mesr_entete.png (logos fournis, marges blanches rognées)
Sortie  : assets/logos/logo_duo_sidebar.png

Traitement non destructif : redimensionnement homothétique (même hauteur, proportions conservées), juxtaposition
sur fond blanc avec une marge. Aucun dessin n'est modifié ; les originaux restent dans assets/logos/originals/.
"""
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
LOGOS = ROOT / "assets" / "logos"


def main(height: int = 200, gap: int = 26, pad: int = 10) -> Path:
    ims = [Image.open(LOGOS / n).convert("RGB") for n in ("logo_men_entete.png", "logo_mesr_entete.png")]
    ims = [im.resize((round(im.width * height / im.height), height), Image.LANCZOS) for im in ims]
    w = sum(im.width for im in ims) + gap + 2 * pad
    out = Image.new("RGB", (w, height + 2 * pad), "white")
    x = pad
    for im in ims:
        out.paste(im, (x, pad)); x += im.width + gap
    dest = LOGOS / "logo_duo_sidebar.png"
    out.save(dest, optimize=True)
    return dest


if __name__ == "__main__":
    print(main())
