"""Animations de chargement : écran d'accueil (première visite), barre de progression pendant les réexécutions,
squelettes des graphiques et apparition progressive des tuiles, panneaux et visuels.

Tout est en CSS (Streamlit n'exécute pas de JavaScript dans st.markdown) ; les animations respectent
« prefers-reduced-motion ». Les couleurs viennent des variables du thème (clair ou sombre) injectées par ui/theme.py.
"""
from __future__ import annotations
from html import escape
import streamlit as st
from core import config as C
from ui.theme import b64

# Étapes réelles du démarrage : (libellé, progression de départ %, progression d'arrivée %)
STEPS = {
    "data": ("Chargement des données", 6, 45),
    "facts": ("Calcul des indicateurs", 45, 72),
    "charts": ("Construction des graphiques", 72, 94),
    "done": ("Tableau de bord prêt", 94, 100),
}

LOADING_CSS = """
/* ================= Barre de progression pendant les réexécutions (filtres, navigation) ================= */
.stApp::before { content: ""; position: fixed; top: 0; left: 0; right: 0; height: 3px; z-index: 100000; pointer-events: none; opacity: 0;
  background: linear-gradient(90deg, transparent 0%, var(--vert) 20%, #fff 50%, var(--or) 80%, transparent 100%); background-size: 50% 100%; background-repeat: no-repeat;
  transition: opacity .25s ease; }
.stApp[data-test-script-state="running"]::before { opacity: 1; animation: tg-indeterminate 1.1s cubic-bezier(.65,.05,.36,1) infinite; }
@keyframes tg-indeterminate { 0% { background-position: -50% 0; } 100% { background-position: 150% 0; } }

/* Éléments en cours de mise à jour : léger voile au lieu de l'opacité brute de Streamlit */
[data-testid="stElementContainer"][data-stale="true"] { opacity: 1 !important; transition: filter .3s ease .25s; }
.stApp[data-test-script-state="running"] [data-testid="stElementContainer"][data-stale="true"] [data-testid="stPlotlyChart"] { filter: saturate(.55) opacity(.7); }

/* ================= Squelettes Streamlit (stSkeleton) et graphiques en cours de dessin ================= */
[data-testid="stSkeleton"] { border-radius: 12px; background: linear-gradient(100deg, var(--panel2) 30%, var(--band) 50%, var(--panel2) 70%) !important;
  background-size: 300% 100% !important; animation: tg-shimmer 1.3s linear infinite; }
[data-testid="stPlotlyChart"] { min-height: 120px; background: linear-gradient(100deg, var(--panel) 30%, var(--band) 50%, var(--panel) 70%);
  background-size: 300% 100%; animation: tg-shimmer 1.3s linear 4, tg-fade-up .55s cubic-bezier(.2,.7,.2,1) both; }
@keyframes tg-shimmer { 0% { background-position: 100% 0; } 100% { background-position: -50% 0; } }

/* ================= Apparition des graphiques ================= */
/* Séries cartésiennes (barres, courbes, points) : dévoilement de gauche à droite */
[data-testid="stPlotlyChart"] .cartesianlayer .plot > g { animation: tg-reveal .9s cubic-bezier(.25,.8,.25,1) .15s both; }
/* Anneaux : rotation et zoom depuis le centre */
[data-testid="stPlotlyChart"] .pielayer { transform-box: fill-box; transform-origin: center; animation: tg-pop .8s cubic-bezier(.2,.9,.25,1.1) .1s both; }
/* Annotations et légende : fondu après les séries */
[data-testid="stPlotlyChart"] .annotation, [data-testid="stPlotlyChart"] .legend { animation: tg-fade .5s ease .6s both; }
@keyframes tg-reveal { from { clip-path: inset(0 100% 0 0); } to { clip-path: inset(0 0 0 0); } }
@keyframes tg-pop { from { opacity: 0; transform: scale(.6) rotate(-35deg); } to { opacity: 1; transform: none; } }

/* ================= Tuiles, panneaux, bandeaux ================= */
.kpi { animation: tg-fade-up .5s cubic-bezier(.2,.7,.2,1) both; transition: transform .18s ease, box-shadow .18s ease; }
.kpi:hover { transform: translateY(-2px); box-shadow: 0 8px 22px rgba(16, 52, 80, .14); }
.kpi-ico { transition: transform .25s ease; }
.kpi:hover .kpi-ico { transform: scale(1.12) rotate(-6deg); }
.kpis > .kpi:nth-child(2), .kpis-row > .kpi:nth-child(2) { animation-delay: .06s; }
.kpis > .kpi:nth-child(3), .kpis-row > .kpi:nth-child(3) { animation-delay: .12s; }
.kpis > .kpi:nth-child(4), .kpis-row > .kpi:nth-child(4) { animation-delay: .18s; }
.kpis > .kpi:nth-child(5), .kpis-row > .kpi:nth-child(5) { animation-delay: .24s; }
.kpis > .kpi:nth-child(n+6), .kpis-row > .kpi:nth-child(n+6) { animation-delay: .30s; }
div[class*="st-key-pn_"], .st-key-banner, div[class*="st-key-reco"], .stTabs [data-baseweb="tab-panel"] { animation: tg-fade-up .5s cubic-bezier(.2,.7,.2,1) both; }
div[class*="st-key-pn_"] { transition: box-shadow .2s ease; }
div[class*="st-key-pn_"]:hover { box-shadow: 0 6px 20px rgba(16, 52, 80, .10); }
@keyframes tg-fade-up { from { opacity: 0; transform: translateY(10px); } to { opacity: 1; transform: none; } }
@keyframes tg-fade { from { opacity: 0; } to { opacity: 1; } }

/* ================= Écran d'accueil ================= */
/* La barre latérale et l'en-tête Streamlit sont dans un autre contexte d'empilement : masqués pendant l'accueil, puis réaffichés en fondu */
section[data-testid="stSidebar"], header[data-testid="stHeader"] { transition: opacity .6s ease .3s; }
.stApp:has(.tg-splash:not(.out)) section[data-testid="stSidebar"], .stApp:has(.tg-splash:not(.out)) header[data-testid="stHeader"] { opacity: 0; transition: none; }
.stApp:has(.tg-splash:not(.out)) { background: var(--petrole) !important; }
[data-testid="stElementContainer"]:has(.tg-splash) { position: absolute !important; width: 0 !important; height: 0 !important; margin: 0 !important; }
.tg-splash { position: fixed; inset: 0; z-index: 100001; display: grid; place-items: center; overflow: hidden;
  background: radial-gradient(1200px 600px at 15% 10%, rgba(255,255,255,.10), transparent 60%),
              radial-gradient(900px 500px at 90% 95%, rgba(18,165,133,.28), transparent 60%),
              linear-gradient(140deg, var(--petrole) 0%, var(--header) 55%, #0E86B8 100%); color: #fff; }
.tg-splash.out { animation: tg-splash-out .7s cubic-bezier(.6,0,.4,1) .35s forwards; }
@keyframes tg-splash-out { to { opacity: 0; visibility: hidden; transform: scale(1.03); } }
.tg-splash .grid { position: absolute; inset: -50%; background-image: linear-gradient(rgba(255,255,255,.05) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.05) 1px, transparent 1px);
  background-size: 46px 46px; transform: perspective(600px) rotateX(55deg); animation: tg-grid 14s linear infinite; mask-image: radial-gradient(closest-side, #000 30%, transparent); }
@keyframes tg-grid { to { background-position: 0 460px; } }
.tg-splash .card { position: relative; display: flex; flex-direction: column; align-items: center; text-align: center; gap: 14px; padding: 24px; max-width: 520px; }
.tg-splash .logo { position: relative; width: 104px; height: 104px; display: grid; place-items: center; margin-bottom: 6px; }
.tg-splash .logo img { width: 84px; height: 84px; border-radius: 50%; background: #fff; padding: 6px; object-fit: contain; box-shadow: 0 10px 30px rgba(0,0,0,.25); animation: tg-breathe 2.4s ease-in-out infinite; }
.tg-splash .ring { position: absolute; inset: 0; border-radius: 50%; border: 3px solid rgba(255,255,255,.18); border-top-color: #fff; border-right-color: var(--or); animation: tg-spin 1.1s linear infinite; }
.tg-splash .ring.r2 { inset: -12px; border-width: 2px; border-color: rgba(255,255,255,.08); border-bottom-color: var(--vert); animation-duration: 1.8s; animation-direction: reverse; }
.tg-splash .pulse { position: absolute; inset: 8px; border-radius: 50%; box-shadow: 0 0 0 0 rgba(255,255,255,.35); animation: tg-pulse 2s ease-out infinite; }
@keyframes tg-spin { to { transform: rotate(360deg); } }
@keyframes tg-breathe { 50% { transform: scale(1.04); } }
@keyframes tg-pulse { 0% { box-shadow: 0 0 0 0 rgba(255,255,255,.35); } 100% { box-shadow: 0 0 0 26px rgba(255,255,255,0); } }
.tg-splash .t1 { font-size: 22px; font-weight: 700; letter-spacing: .2px; line-height: 1.25; color: #fff; animation: tg-fade-up .6s ease both; }
.tg-splash .t2 { font-size: 13px; opacity: .82; line-height: 1.4; color: #fff; animation: tg-fade-up .6s ease .1s both; }
.tg-splash .bars { display: flex; align-items: flex-end; gap: 5px; height: 34px; margin: 8px 0 2px 0; }
.tg-splash .bars i { display: block; width: 7px; border-radius: 3px; background: rgba(255,255,255,.85); animation: tg-eq 1.1s ease-in-out infinite; }
.tg-splash .bars i:nth-child(2) { animation-delay: .1s; background: var(--vert); } .tg-splash .bars i:nth-child(3) { animation-delay: .2s; }
.tg-splash .bars i:nth-child(4) { animation-delay: .3s; background: var(--or); } .tg-splash .bars i:nth-child(5) { animation-delay: .4s; }
.tg-splash .bars i:nth-child(6) { animation-delay: .5s; background: var(--vert); } .tg-splash .bars i:nth-child(7) { animation-delay: .6s; }
@keyframes tg-eq { 0%, 100% { height: 8px; } 50% { height: 34px; } }
.tg-splash .track { width: min(340px, 78vw); height: 6px; border-radius: 99px; background: rgba(255,255,255,.18); overflow: hidden; }
.tg-splash .fill { height: 100%; border-radius: 99px; background: linear-gradient(90deg, var(--vert), #fff 60%, var(--or)); background-size: 200% 100%;
  animation: tg-progress 1.6s cubic-bezier(.2,.7,.2,1) forwards, tg-sheen 1.4s linear infinite; }
@keyframes tg-progress { from { width: var(--from); } to { width: var(--to); } }
@keyframes tg-sheen { to { background-position: -200% 0; } }
.tg-splash .step { display: flex; align-items: center; gap: 8px; font-size: 12.5px; color: #fff; opacity: .92; min-height: 20px; animation: tg-fade .4s ease both; }
.tg-splash .step .dot { width: 7px; height: 7px; border-radius: 50%; background: var(--or); box-shadow: 0 0 0 4px rgba(255,255,255,.12); animation: tg-breathe 1s ease-in-out infinite; }
.tg-splash .pct { font-variant-numeric: tabular-nums; opacity: .7; }
.tg-splash .src { position: absolute; bottom: 22px; left: 0; right: 0; text-align: center; font-size: 11px; color: #fff; opacity: .55; }

/* ================= Mouvement réduit ================= */
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { animation-duration: .01ms !important; animation-iteration-count: 1 !important; transition-duration: .01ms !important; }
  .tg-splash .fill { width: var(--to); }
}
@media print { .tg-splash, .stApp::before { display: none !important; } }
"""


def inject_css() -> None:
    st.markdown(f"<style>{LOADING_CSS}</style>", unsafe_allow_html=True)


def first_visit() -> bool:
    return not st.session_state.get("_booted", False)


def splash_html(step: str) -> str:
    label, a, b = STEPS[step]
    logo = b64(str(C.LOGO_EMBLEME))
    done = step == "done"
    return (f'<div class="tg-splash{" out" if done else ""}" role="status" aria-live="polite" aria-label="{escape(label)}">'
            '<div class="grid" aria-hidden="true"></div><div class="card">'
            f'<div class="logo" aria-hidden="true"><span class="pulse"></span><span class="ring r2"></span><span class="ring"></span>'
            f'<img src="data:image/png;base64,{logo}" alt=""></div>'
            f'<div class="t1">{escape(C.APP_TITLE)}</div>'
            '<div class="t2">Offre de formation · Enseignement supérieur · Financement · Insertion des diplômés</div>'
            '<div class="bars" aria-hidden="true">' + "<i></i>" * 7 + "</div>"
            f'<div class="track"><div class="fill" style="--from:{a}%;--to:{b}%"></div></div>'
            f'<div class="step"><span class="dot"></span>{escape(label)}…<span class="pct">{b} %</span></div>'
            '</div><div class="src">Données : portail opendata.gouv.tg</div></div>')


class Splash:
    """Écran d'accueil affiché pendant le premier chargement d'une session, mis à jour à chaque étape réelle."""

    def __init__(self) -> None:
        self.on = first_visit()
        self.slot = st.empty() if self.on else None
        self.step("data")

    def step(self, name: str) -> None:
        if self.on:
            self.slot.markdown(splash_html(name), unsafe_allow_html=True)

    def finish(self) -> None:
        if self.on:
            self.step("done")   # fondu de sortie en CSS
        st.session_state["_booted"] = True
