"""Feuilles de style : thème clair (initial) et thème sombre, appliqués à toute l'application.

Gabarit visuel : bandeau institutionnel bleu en haut, barre latérale claire avec la marque et la navigation,
cartes blanches arrondies à ombre douce, tuiles d'indicateurs pastel (grand chiffre, libellé court, icône à droite).

Streamlit ne permet pas de changer de thème depuis le code pour une seule session : le thème est donc
porté par des variables CSS injectées à chaque exécution (clair ou sombre), qui recolorent la navigation,
les panneaux, les widgets, les tableaux, les fenêtres de détails et, via ui/charts.py, les graphiques et la carte.
"""
from __future__ import annotations
import base64
from functools import lru_cache
import streamlit as st
from core import config as C


@lru_cache(maxsize=8)
def b64(path: str) -> str:
    with open(path, "rb") as f:
        return base64.b64encode(f.read()).decode()


def is_dark() -> bool:
    return bool(st.session_state.get("f_dark", False))


def tokens() -> dict:
    return C.TOKENS["dark" if is_dark() else "light"]


def _vars(t: dict) -> str:
    return ";".join(f"--{k.replace('_', '-')}:{v}" for k, v in t.items())


BASE_CSS = """
@import url('https://fonts.googleapis.com/css2?family=Questrial&display=swap');  /* repli libre si Century Gothic n'est pas installée */
html, body { font-size: 14px; }
html, body, .stApp, .stMarkdown, [data-testid="stMarkdownContainer"], button, input, textarea, [data-baseweb="tab"], [data-testid="stMetricValue"], [role="dialog"] {
  font-family: 'Century Gothic', 'CenturyGothic', AppleGothic, 'Questrial', sans-serif; }
span[data-testid="stIconMaterial"], .msr { font-family: 'Material Symbols Rounded' !important; font-weight: normal; font-style: normal; line-height: 1;
  letter-spacing: normal; text-transform: none; white-space: nowrap; direction: ltr; -webkit-font-feature-settings: 'liga'; font-feature-settings: 'liga'; }

/* ---------- Surfaces ---------- */
.stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"] { background: var(--bg) !important; color: var(--text); }
header[data-testid="stHeader"] { background: transparent !important; height: 0; pointer-events: none; }
header[data-testid="stHeader"] * { pointer-events: none !important; }
header[data-testid="stHeader"] button, header[data-testid="stHeader"] button *, [data-testid="stExpandSidebarButton"], [data-testid="stExpandSidebarButton"] * { pointer-events: auto !important; }
[data-testid="stExpandSidebarButton"] { background: rgba(255,255,255,.16) !important; border-radius: 10px; }
[data-testid="stExpandSidebarButton"] svg, [data-testid="stExpandSidebarButton"] span { color: #fff !important; fill: #fff !important; }
[data-testid="stMainMenu"], [data-testid="stToolbarActions"], [data-testid="stAppDeployButton"], [data-testid="stDecoration"] { display: none !important; }
.block-container, [data-testid="stMainBlockContainer"] { padding: 0 1.75rem 30px 1.75rem !important; max-width: none !important; }
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"] { gap: 16px; }
.stMarkdown, .stMarkdown p, .stMarkdown li, [data-testid="stMarkdownContainer"] { color: var(--text); }
h1, h2, h3, h4 { color: var(--title) !important; letter-spacing: -0.01em; }
h2 { font-size: 16px !important; margin-top: .4rem; } h3 { font-size: 15px !important; font-weight: 700 !important; }
a { color: var(--bleu); }
[data-testid="stCaptionContainer"], .stCaption, small { color: var(--muted) !important; }
hr { border-color: var(--border) !important; }

/* ---------- Barre latérale : marque, navigation, sources en pied ---------- */
section[data-testid="stSidebar"] { background: var(--panel) !important; border-right: 1px solid var(--border); }
section[data-testid="stSidebar"][aria-expanded="true"] { width: 250px !important; min-width: 250px !important; max-width: 250px !important; }
section[data-testid="stSidebar"] * { color: var(--text); }
[data-testid="stSidebarContent"] { display: flex; flex-direction: column; min-height: 100%; }
[data-testid="stSidebarHeader"] { order: 0; height: 0 !important; min-height: 0 !important; padding: 0 !important; position: relative; z-index: 5; }
[data-testid="stSidebarCollapseButton"] { position: absolute; right: 10px; top: 14px; }
[data-testid="stSidebarUserContent"] { order: 1; padding: 18px 18px 0 18px !important; }
[data-testid="stSidebarNav"] { order: 2; padding: 14px 10px; }
[data-testid="stSidebarContent"]::after { order: 3; content: var(--sb-foot); margin-top: auto; display: block; padding: 12px 16px 16px 16px; border-top: 1px solid var(--border);
  font-size: 10.5px; line-height: 1.4; color: var(--muted); white-space: normal; }
.sb-brand { display: flex; align-items: center; gap: 10px; padding: 0 22px 16px 18px; margin: 0 -18px; border-bottom: 1px solid var(--border); }
.sb-brand img { width: 54px; height: auto; object-fit: contain; flex: 0 0 auto; background: #fff; border-radius: 8px; }
.sb-brand .n { display: block; font-weight: 700; font-size: 15px; line-height: 1.25; color: var(--brand) !important; letter-spacing: .4px; }
.sb-brand .s { display: block; font-size: 11.5px; line-height: 1.3; color: var(--muted) !important; margin-top: 1px; }
[data-testid="stNavSectionHeader"] { display: none !important; }
[data-testid="stSidebarNavItems"] { gap: 4px; display: flex; flex-direction: column; padding: 0; }
[data-testid="stSidebarNavLink"] { border-radius: 10px; margin: 0; padding: 11px 14px !important; min-height: 0; gap: 12px !important; transition: background .15s; }
[data-testid="stSidebarNavLink"] span, [data-testid="stSidebarNavLink"] p { color: var(--text) !important; font-size: 14px; font-weight: 500; line-height: 1.25; }
[data-testid="stSidebarNavLink"] > span:last-child, [data-testid="stSidebarNavLink"] > span:last-child * { white-space: normal !important; overflow: visible !important; text-overflow: clip !important; }
[data-testid="stSidebarNavLink"] span[data-testid="stIconMaterial"] { font-size: 18px; color: inherit !important; opacity: .85; }
[data-testid="stSidebarNavLink"]:hover { background: var(--panel2) !important; }
[data-testid="stSidebarNavLink"][aria-current="page"] { background: var(--nav-active-bg) !important; }
[data-testid="stSidebarNavLink"][aria-current="page"] span, [data-testid="stSidebarNavLink"][aria-current="page"] p { color: var(--nav-active-fg) !important; font-weight: 600; }
[data-testid="stSidebarNavSeparator"], [data-testid="stSidebarNavViewButton"] { display: none !important; }

/* ---------- Bandeau institutionnel (en-tête bleu) ---------- */
.st-key-topbar { position: sticky; top: 0; z-index: 990; background: var(--header); color: #fff; min-height: 64px; justify-content: center;
  margin: -1rem -1.75rem 6px -1.75rem; width: calc(100% + 3.5rem) !important; max-width: none !important; padding: 0 24px !important; box-shadow: 0 2px 8px rgba(0,0,0,.12); }
.st-key-topbar [data-testid="stHorizontalBlock"] { align-items: center; gap: 12px; }
.st-key-topbar [data-testid="stHorizontalBlock"] { min-height: 64px; }
.st-key-topbar [data-testid="stElementContainer"] { margin: 0 !important; }
.tb-brand { display: flex; align-items: center; gap: 14px; height: 64px; min-width: 0; }
.tb-logo { flex: 0 0 auto; width: 42px; height: 42px; border-radius: 50%; background: #fff; padding: 2px; display: grid; place-items: center; }
.tb-logo img { width: 100% !important; height: 100% !important; object-fit: contain; display: block; margin: 0; border-radius: 50%; }
.tb-sep { display: none; }
.tb-txt { min-width: 0; display: flex; flex-direction: column; justify-content: center; gap: 2px; }
[data-testid="stAppViewContainer"]:has(> section[data-testid="stSidebar"][aria-expanded="false"]) .st-key-topbar { padding-left: 4.4rem !important; }  /* place du bouton d'ouverture de la barre latérale */
.tb-brand .t1 { color: #fff !important; font-size: 15px; font-weight: 600; line-height: 1.3; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.tb-brand .t1 { letter-spacing: .2px; }
.tb-brand .t2 { color: #fff !important; opacity: .85; font-size: 12px; font-weight: 400; line-height: 1.3; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.tb-brand .t2 span + span::before { content: "·"; margin: 0 5px; }
.st-key-topbar .stButton button { min-height: 36px; height: 36px; padding: 0 14px; border-radius: 18px !important; border: none !important; background: rgba(255,255,255,.15) !important; transition: background .15s; }
.st-key-topbar .stButton button:hover { background: rgba(255,255,255,.26) !important; }
.st-key-topbar .stButton button p, .st-key-topbar .stButton button span { color: #fff !important; font-weight: 600; font-size: 13px; }
.st-key-topbar [data-testid="stBaseButton-primary"] { background: #fff !important; }
.st-key-topbar [data-testid="stBaseButton-primary"] p, .st-key-topbar [data-testid="stBaseButton-primary"] span { color: var(--header) !important; }
.st-key-btn_theme button { width: 36px !important; min-width: 36px; padding: 0 !important; border-radius: 50% !important; }
.st-key-btn_theme { display: flex; justify-content: flex-end; }

/* ---------- Bandeau de page ---------- */
.st-key-banner { background: var(--panel); border: none; border-radius: 14px; padding: 16px 22px !important; margin-bottom: 0; box-shadow: var(--shadow); }
.st-key-banner [data-testid="stHorizontalBlock"] { align-items: center; }
.bn-title { font-size: 22px; font-weight: 700; color: var(--title); line-height: 1.25; margin: 0 0 3px 0; padding: 0; }
.bn-sub { font-size: 13px; color: var(--muted); line-height: 1.4; }
.st-key-banner .stMarkdown, .st-key-banner [data-testid="stMarkdownContainer"] { overflow: visible !important; }
.st-key-banner { gap: 12px !important; }
.st-key-banner [data-testid="stButtonGroup"] [role="radiogroup"] { background: var(--panel2); border: 1px solid var(--border); border-radius: 10px; padding: 3px; gap: 3px; display: inline-flex; flex-wrap: wrap; width: auto; }
.st-key-banner button[data-variant="segmented_control"] { border: 0 !important; border-radius: 8px !important; background: transparent !important; min-height: 32px; padding: 4px 16px; margin: 0 !important; }
.st-key-banner button[data-variant="segmented_control"]:hover { background: var(--panel) !important; }
.st-key-banner button[data-variant="segmented_control"] p { font-size: 13px; font-weight: 600; color: var(--muted) !important; }
.st-key-banner button[data-variant="segmented_control"][aria-checked="true"] { background: var(--header) !important; box-shadow: 0 1px 3px rgba(0,0,0,.12); }
.st-key-banner button[data-variant="segmented_control"][aria-checked="true"] p { color: #fff !important; }
.st-key-banner [data-testid="stColumn"]:last-child [data-testid="stVerticalBlock"] { align-items: flex-end; }
.prio-act { font-size: 13px; line-height: 1.5; color: var(--text); margin: 2px 0 6px 0; }
[data-testid="stBaseButton-tertiary"] p { color: var(--header) !important; font-weight: 600; font-size: 13px; }
.st-key-banner .stButton { display: flex; justify-content: flex-end; }
.st-key-banner .stButton button { background: var(--petrole) !important; border: 0 !important; color: #fff !important; font-weight: 600; border-radius: 10px !important; min-height: 0; padding: 9px 18px; width: auto !important; white-space: nowrap; }
.st-key-banner .stButton button:hover { background: var(--header) !important; }
.st-key-banner .stButton button p, .st-key-banner .stButton button span { color: #fff !important; font-weight: 600; font-size: 14px; }

/* ---------- Filtres actifs ---------- */
.scope { display:flex; flex-wrap:wrap; align-items:center; gap:6px; font-size:12px; color: var(--muted); margin: 0 0 .3rem 0; }
.scope .lbl { font-weight: 700; color: var(--text); margin-right: 2px; }
.pill { display:inline-flex; align-items:center; gap:4px; padding: 3px 10px; border-radius: 999px; background: var(--panel); border: 1px solid var(--border); color: var(--text); white-space: nowrap; }
.pill.on { background: var(--nav-active-bg); border-color: var(--header); color: var(--nav-active-fg); font-weight: 600; }
.pill.off { border-style: dashed; color: var(--muted); }
.pill .msr { font-size: 15px; }

/* ---------- Panneaux (cartes blanches) ---------- */
div[class*="st-key-pn_"] { background: var(--panel); border: none; border-radius: 14px; padding: 14px 16px 10px 16px !important; box-shadow: var(--shadow); gap: 6px !important; }
div[class*="st-key-pn_"] [data-testid="stMarkdownContainer"], .st-key-banner [data-testid="stMarkdownContainer"], .st-key-topbar [data-testid="stMarkdownContainer"] { margin-bottom: 0 !important; }
.pn-title { font-weight: 700; font-size: 15px; color: var(--title); margin: 0; line-height: 1.3; }
.pn-sub { font-size: 12px; color: var(--muted); margin: 0 0 4px 0; }

/* ---------- Tuiles d'indicateurs ---------- */
.kpis { display: flex; flex-direction: column; gap: 12px; }
.kpis-row { display: grid; grid-template-columns: repeat(auto-fit, minmax(175px, 1fr)); gap: 12px; margin-bottom: 4px; }
.kpi { display: flex; justify-content: space-between; align-items: center; gap: 10px; border-radius: var(--radius); padding: 16px 18px; box-shadow: var(--shadow); min-height: 84px;
  background: var(--k-blue); outline: none; overflow-wrap: anywhere; }
.kpi:focus-visible { outline: 3px solid var(--focus); outline-offset: 2px; }
.kpi-blue { background: var(--k-blue); } .kpi-teal { background: var(--k-mint); } .kpi-sky { background: var(--k-sky); }
.kpi-orange { background: var(--k-peach); } .kpi-red { background: var(--k-pink); } .kpi-green { background: var(--k-lav); }
.kpi-val { font-size: 22px; font-weight: 700; line-height: 1.15; color: var(--text); font-variant-numeric: tabular-nums; }
.kpi-val small { font-size: 13px; font-weight: 600; margin-left: 4px; color: var(--muted); }
.kpi-lab { font-size: 12.5px; color: var(--muted); margin-top: 3px; line-height: 1.3; }
.kpi-sub { font-size: 11.5px; color: var(--muted); margin-top: 3px; opacity: .9; }
.kpi-ico { font-size: 24px !important; color: var(--kpi-ico); opacity: .85; flex: 0 0 auto; }

/* ---------- Grilles du gabarit : grid-3 (indicateurs 250–300 px | centre | carte), grid-2, grid-3eq ---------- */
div[class*="st-key-g3_"] [data-testid="stHorizontalBlock"]:not([data-testid="stColumn"] [data-testid="stHorizontalBlock"]) > [data-testid="stColumn"]:first-child { flex: 0 0 clamp(250px, 21%, 300px) !important; width: clamp(250px, 21%, 300px) !important; min-width: 250px !important; }
div[class*="st-key-g3_"] [data-testid="stHorizontalBlock"], div[class*="st-key-gr_"] [data-testid="stHorizontalBlock"] { gap: 16px !important; align-items: flex-start; }
div[class*="st-key-g3_"] [data-testid="stColumn"] > [data-testid="stVerticalBlock"], div[class*="st-key-gr_"] [data-testid="stColumn"] > [data-testid="stVerticalBlock"] { gap: 16px; }
.st-key-pn_meth .stTabs [data-baseweb="tab-panel"] { box-shadow: none; padding: 12px 0 0 0 !important; }
.st-key-pn_iafe { background: var(--panel); border-radius: var(--radius); padding: 14px 16px 10px 16px !important; box-shadow: var(--shadow); gap: 8px !important; }

/* ---------- Pastilles de statut de preuve ---------- */
.chip { display:inline-block; font-size:.64rem; font-weight:700; padding:0 6px; border-radius:4px; border:1.5px solid var(--title); white-space:nowrap; vertical-align:middle; letter-spacing:.02em; line-height: 1.45; }
.chip-observation { background: var(--title); color: var(--panel); }
.chip-calcul { background: transparent; color: var(--title); }
.chip-proxy { background: transparent; color: var(--text); border:1.5px dashed var(--muted); }
.chip-estimation { background: repeating-linear-gradient(135deg, var(--panel2), var(--panel2) 4px, var(--border) 4px, var(--border) 8px); color: var(--text); border:1.5px dashed var(--muted); }
.chip-hypothese { background: transparent; color: var(--text); border:1.5px dotted var(--muted); font-style: italic; }

/* ---------- Encarts ---------- */
.callout { border-left: 4px solid var(--header); background: var(--panel2); padding: 8px 12px; border-radius: 10px; margin: 0; font-size: 13px; line-height: 1.45; color: var(--text); }
.callout .ct { font-weight: 700; color: var(--title); margin-bottom: 2px; }
.callout.warn { border-left-color: var(--or); background: var(--t-financement); }
.callout.risk { border-left-color: var(--rouge); background: var(--t-insertion); }
.callout.ok { border-left-color: var(--vert); background: var(--t-formation); }
.alert-strip { display:flex; gap:10px; align-items:flex-start; background: var(--t-financement); border-radius: 12px; padding: 8px 12px; font-size: 13px; color: var(--text); margin: 0 0 .7rem 0; line-height: 1.4; }
.alert-strip .msr { color: var(--v-financement); font-size: 22px; }

/* ---------- Bandeau de recommandation ---------- */
div[class*="st-key-reco"] { background: var(--signal-bg); border: 1px solid var(--signal-bd); border-left: 6px solid var(--signal);
  border-radius: 14px; padding: 16px 20px !important; box-shadow: var(--shadow); }
div[class*="st-key-reco"] [data-testid="stHorizontalBlock"] { align-items: center; }
.reco { display: flex; align-items: center; gap: 16px; }
.reco .bell { flex: 0 0 auto; width: 46px; height: 46px; border-radius: 50%; background: #E8890C; display: flex; align-items: center; justify-content: center; }
.reco .bell .msr { font-size: 22px; color: #fff; }
.reco .k { font-size: 11.5px; font-weight: 700; letter-spacing: .08em; color: var(--signal-tag); text-transform: uppercase; margin-bottom: 3px; }
.reco .t { font-size: 15px; line-height: 1.5; color: var(--text); }
.reco .t b { color: var(--title); }
div[class*="st-key-reco"] .stDownloadButton button { background: #c0392b !important; border: 0 !important; border-radius: 9px !important; min-height: 0; padding: 10px 18px; }
div[class*="st-key-reco"] .stDownloadButton button p, div[class*="st-key-reco"] .stDownloadButton button span { color: #fff !important; font-weight: 600; font-size: 13.5px; }

/* ---------- Priorités ---------- */
.prio { display:flex; gap:12px; align-items:center; padding: 9px 0; border-bottom: 1px solid var(--border); font-size: 13px; color: var(--text); }
.prio:last-child { border-bottom: none; }
.prio .tag { flex: 0 0 auto; font-size: 11px; font-weight: 600; padding: 2px 9px; border-radius: 999px; background: var(--k-sky); color: var(--title); white-space: nowrap; }
.prio .tag.p1 { background: var(--rouge); color: #fff; }
.prio .tag.p2 { background: var(--or); color: #3A2400; }

/* ---------- Pied de visuel (source) ---------- */
.viz-foot { font-size: 11px; color: var(--muted); margin: -10px 0 0 0; line-height: 1.2; text-align: right; cursor: help; }
.viz-foot .msr { font-size: 15px; opacity: .7; }
.viz-foot a { color: var(--muted); text-decoration: underline dotted; }

/* ---------- Widgets natifs ---------- */
[data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label, .stRadio label p, .stCheckbox label p, [data-testid="stToggle"] label p { color: var(--text) !important; }
[data-testid="stWidgetLabel"] p { font-size: 12.5px !important; font-weight: 600; }
.stRadio [role="radiogroup"] { gap: .2rem 1.1rem; }
.stRadio label p { font-size: 12px; color: var(--muted) !important; }
[data-baseweb="select"] > div, [data-baseweb="input"], [data-baseweb="input"] > div, [data-baseweb="base-input"], textarea { background: var(--panel) !important; border-color: var(--border) !important; color: var(--text) !important; border-radius: 8px !important; }
[data-baseweb="select"] *, [data-baseweb="input"] input { color: var(--text) !important; }
[data-baseweb="select"] svg { fill: var(--muted) !important; }
[data-baseweb="tag"] { background: var(--nav-active-bg) !important; }
[data-baseweb="tag"] span { color: var(--nav-active-fg) !important; }
[data-baseweb="popover"] ul, [data-baseweb="popover"] [role="listbox"], [data-baseweb="menu"] { background: var(--panel) !important; }
[data-baseweb="popover"] li, [data-baseweb="popover"] li * { color: var(--text) !important; }
[data-baseweb="popover"] li:hover, [data-baseweb="popover"] li[aria-selected="true"] { background: var(--panel2) !important; }
div[data-baseweb="tooltip"], div[data-baseweb="tooltip"] > div, [data-baseweb="tooltip"] [role="tooltip"] { background: var(--panel2) !important; color: var(--text) !important; border-radius: 8px; }
[data-testid="stTooltipContent"], [data-testid="stTooltipContent"] * { color: var(--text) !important; }
[data-testid="stSlider"] [data-testid="stSliderTickBarMin"], [data-testid="stSlider"] [data-testid="stSliderTickBarMax"], [data-testid="stSliderThumbValue"] { color: var(--text) !important; }
.stButton button, [data-testid="stBaseButton-secondary"], .stDownloadButton button, [data-testid="stPopover"] button { background: var(--panel) !important; color: var(--text) !important; border-color: var(--border) !important; border-radius: 10px; }
.stButton button:hover, .stDownloadButton button:hover { border-color: var(--header) !important; }
[data-testid="stBaseButton-primary"] { background: var(--petrole) !important; border-color: var(--petrole) !important; }
[data-testid="stBaseButton-primary"] p { color: #fff !important; }
.stTabs [data-baseweb="tab-list"] { gap: 6px; border-bottom: 1px solid var(--border); }
.stTabs [data-baseweb="tab"] { font-weight: 600; color: var(--muted); background: transparent !important; padding: 8px 6px; }
.stTabs [data-baseweb="tab"] p { color: inherit !important; font-size: 14px; }
.stTabs [aria-selected="true"] { color: var(--header) !important; }
.stTabs [data-baseweb="tab-highlight"] { background: var(--header) !important; height: 3px; border-radius: 3px; }
.stTabs [data-baseweb="tab-border"] { background: var(--border) !important; }
.stTabs [data-baseweb="tab-panel"] { background: var(--panel); border-radius: 0 0 14px 14px; padding: 16px 18px !important; box-shadow: var(--shadow); }
[data-testid="stExpander"] details { background: var(--panel) !important; border: 1px solid var(--border) !important; border-radius: 12px; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] summary * { color: var(--header) !important; font-size: 12.5px; font-weight: 600; }
[data-testid="stExpanderDetails"] { color: var(--text); }
[data-testid="stMetricLabel"] *, [data-testid="stMetricValue"] { color: var(--text) !important; }
[data-testid="stAlert"] { border-radius: 12px; }
[data-testid="stAlert"] * { color: var(--text) !important; }
[data-testid="stAlertContainer"] { background: var(--panel2) !important; border: 1px solid var(--border); }
div[data-testid="stDataFrame"], div[data-testid="stTable"] { border: 1px solid var(--border); border-radius: 10px; }
button[data-variant="segmented_control"] { background: var(--panel) !important; color: var(--text) !important; border-color: var(--border) !important; }
button[data-variant="segmented_control"] p { color: var(--text) !important; font-size: 13px; }
button[data-variant="segmented_control"][aria-checked="true"] { background: var(--nav-active-bg) !important; color: var(--nav-active-fg) !important; border-color: var(--header) !important; }
button[data-variant="segmented_control"][aria-checked="true"] p { color: var(--nav-active-fg) !important; font-weight: 600; }
[data-testid="stPlotlyChart"] { border-radius: 12px; overflow: hidden; }
div[class*="st-key-pn_"] [data-testid="stVerticalBlockBorderWrapper"] { border-radius: 12px; }

/* ---------- Fenêtre « Détails » ---------- */
div[role="dialog"] { background: var(--panel) !important; color: var(--text) !important; border: 1px solid var(--border); border-radius: 14px !important; }
div[role="dialog"] h2 { font-size: 18px !important; font-weight: 700 !important; color: var(--title) !important; }
div[role="dialog"] h3 { color: var(--brand) !important; font-size: 16px !important; font-weight: 700 !important; margin: 16px 0 6px 0; }
div[role="dialog"] p, div[role="dialog"] li { color: var(--text) !important; font-size: 14px; line-height: 1.6; }
div[role="dialog"] button[aria-label="Close"] svg { fill: var(--text) !important; }
.gl { display:grid; grid-template-columns: 170px 1fr; gap: 4px 12px; font-size: .86rem; margin: .2rem 0 .4rem 0; }
.gl dt { font-weight: 700; color: var(--title); } .gl dd { margin: 0; color: var(--text); }

/* ---------- Panneau « Filtres » ---------- */
.st-key-filterpanel { position: relative; width: 100%; z-index: 20; margin: 0 0 14px 0; overflow: visible;
  background: var(--panel); border: 1px solid var(--border); border-radius: 14px; box-shadow: var(--shadow); padding: 14px 18px !important; gap: 8px !important; }
.st-key-fp_header [data-testid="stHorizontalBlock"] { flex-wrap: nowrap; gap: 10px; align-items: center; }
.st-key-fp_header [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; }
.st-key-fp_header [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child { flex: 1 1 auto !important; }
.fp-title { font-size: 15px; font-weight: 700; color: var(--title); margin: 0; }
.fp-title span { margin-left: 8px; color: var(--muted); font-size: 11px; font-weight: 500; }
.st-key-fp_header .stButton button { min-height: 34px; white-space: nowrap; }
.st-key-fp_grid [data-testid="stHorizontalBlock"] { display: grid; grid-template-columns: 1.1fr 1.25fr 1fr .9fr; gap: 18px; align-items: start; }
.st-key-fp_grid [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { width: auto !important; min-width: 0 !important; flex: initial !important; }
.st-key-fp_grid [data-testid="stVerticalBlock"] { gap: 8px; }
.fp-sec { font-size: 11px; font-weight: 700; text-transform: uppercase; letter-spacing: .08em; color: var(--muted); margin: 6px 0 0 0; border-top: 1px solid var(--border); padding-top: 8px; }
.st-key-filterpanel [data-testid="stWidgetLabel"] p { font-size: 12px !important; color: var(--muted) !important; }
.fp-note { font-size: .78rem; color: var(--muted); line-height: 1.4; margin: 0 0 .25rem 0; }
.fp-na { font-size: .78rem; color: var(--muted); border: 1px dashed var(--border); border-radius: 8px; padding: 6px 9px; margin: .2rem 0; }

/* ---------- Accessibilité ---------- */
a:focus-visible, button:focus-visible, input:focus-visible, [role="tab"]:focus-visible, [role="button"]:focus-visible { outline: 3px solid var(--focus) !important; outline-offset: 2px; }

/* ---------- Petits écrans ---------- */
@media (max-width: 900px) {
  .bn-title { font-size: 19px; }
  .tb-brand .t2 { display: none; }
  .kpi-val { font-size: 20px; }
  div[class*="st-key-g3_"] [data-testid="stColumn"]:first-child { flex: 1 1 100% !important; width: 100% !important; }
  .gl { grid-template-columns: 1fr; }
  .reco { flex-direction: column; align-items: flex-start; }
}
@media (max-width: 1150px) {
  [data-testid="stMainBlockContainer"] [data-testid="stHorizontalBlock"] { flex-wrap: wrap; row-gap: 1rem; }
  [data-testid="stMainBlockContainer"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { flex: 1 1 320px !important; min-width: min(320px, 100%) !important; }
  .st-key-topbar [data-testid="stHorizontalBlock"], .st-key-banner [data-testid="stHorizontalBlock"], .st-key-fp_header [data-testid="stHorizontalBlock"] { flex-wrap: nowrap; }
  .st-key-topbar [data-testid="stHorizontalBlock"] > [data-testid="stColumn"], .st-key-banner [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
  .st-key-fp_header [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { flex: 0 0 auto !important; width: auto !important; min-width: 0 !important; }
  .st-key-topbar [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child, .st-key-banner [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child { flex: 1 1 0 !important; min-width: 0 !important; }
  .st-key-topbar .stButton button, .st-key-banner .stButton button { white-space: nowrap; width: auto !important; }
  .st-key-fp_grid [data-testid="stHorizontalBlock"] { grid-template-columns: repeat(2, minmax(0, 1fr)); flex-wrap: initial; }
  .st-key-fp_grid [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { flex: initial !important; min-width: 0 !important; }
}
@media (max-width: 640px) {
  .tb-brand .t1 { font-size: 13px; }
  .st-key-banner [data-testid="stHorizontalBlock"] { flex-wrap: wrap; }
  .st-key-banner [data-testid="stHorizontalBlock"] > [data-testid="stColumn"] { flex: 1 1 100% !important; }
  .st-key-fp_grid [data-testid="stHorizontalBlock"] { grid-template-columns: minmax(0, 1fr); }
}

/* ---------- Impression ---------- */
@media print {
  section[data-testid="stSidebar"], header, [data-testid="stToolbar"], .st-key-filterpanel, .stButton, .stDownloadButton, [data-testid="stElementToolbar"] { display:none !important; }
  .st-key-topbar { position: static; }
  .block-container { max-width:100% !important; padding:0 !important; }
  .kpi, .callout, .viz-foot, div[class*="st-key-pn_"] { break-inside: avoid; box-shadow: none !important; }
  a { color: inherit !important; text-decoration: none !important; }
}
"""

DARK_EXTRA = """
/* Les tableaux interactifs sont dessinés sur un canevas : inversion contrôlée pour le thème sombre */
div[data-testid="stDataFrame"] canvas, div[data-testid="stDataFrame"] [data-testid="stDataFrameResizable"] { filter: invert(0.88) hue-rotate(180deg); }
[data-testid="stSidebarCollapseButton"] svg, [data-testid="stMainMenu"] svg { fill: var(--text) !important; color: var(--text) !important; }
[data-testid="stSidebarCollapseButton"] span { color: var(--text) !important; }
.modebar-btn path { fill: var(--muted) !important; }
"""


SIGNAL = {"light": "--signal: #E8890C; --signal-bg: #FFF4E0; --signal-bd: #F5C77E; --signal-tag: #B4650A;",
          "dark": "--signal: #F2A541; --signal-bg: #3A2A12; --signal-bd: #7A5418; --signal-tag: #F6C48D;"}


def inject_css() -> None:
    t = tokens()
    foot = C.SOURCES_FOOTER.replace('"', '\\"')
    css = (f"<style>:root, .stApp {{ {_vars(t)}; --radius: 14px; --or: {t['or_']}; {SIGNAL['dark' if is_dark() else 'light']} --sb-foot: \"{foot}\"; color-scheme: {'dark' if is_dark() else 'light'}; }}\n"
           f"{BASE_CSS}\n{DARK_EXTRA if is_dark() else ''}</style>")
    st.markdown(css, unsafe_allow_html=True)
