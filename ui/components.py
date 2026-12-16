"""Composants d'interface réutilisables : tuiles KPI, pastilles de preuve, encarts, panneaux, pieds de visuel, exports."""
from __future__ import annotations
import re
from contextlib import contextmanager
from html import escape
import pandas as pd
import streamlit as st
from core import config as C
from core.formatting import fmt_num, ND
from ui import charts as G
from ui.theme import is_dark


def chip(preuve: str) -> str:
    key = (preuve or "").split(" ")[0].upper().replace("È", "E").replace("É", "E")
    cls = {"OBSERVATION": "observation", "CALCUL": "calcul", "PROXY": "proxy", "ESTIMATION": "estimation", "HYPOTHESE": "hypothese"}.get(key, "calcul")
    label = (preuve or "").split(" (")[0].upper()
    tip = escape(C.EVIDENCE.get(label, C.EVIDENCE.get("HYPOTHÈSE" if cls == "hypothese" else label, "")))
    return f'<span class="chip chip-{cls}" title="{tip}">{escape(label)}</span>'


def callout(kind: str, title: str, body: str) -> None:
    """Encart compact : titre seul, le texte complet au survol (moins de texte à l'écran)."""
    import re
    cls = {"info": "", "warn": " warn", "risk": " risk", "ok": " ok"}[kind]
    tip = escape(re.sub(r"<[^>]+>", "", body), quote=True)
    st.markdown(f'<div class="callout{cls}" role="note" title="{tip}" aria-label="{escape(title)}. {tip}"><div class="ct">{escape(title)} '
                f'<span class="msr" aria-hidden="true" style="font-size:15px;vertical-align:-3px;opacity:.6">info</span></div></div>', unsafe_allow_html=True)


def alert_strip(html: str, icon: str = "warning") -> None:
    st.markdown(f'<div class="alert-strip" role="note"><span class="msr" aria-hidden="true">{icon}</span><div>{html}</div></div>', unsafe_allow_html=True)


# Teintes des tuiles, dans l'ordre du gabarit de référence (kpi-blue, kpi-teal, kpi-sky, kpi-orange, kpi-red, kpi-green)
TONE_CLASS = {"blue": "blue", "mint": "teal", "teal": "teal", "sky": "sky", "peach": "orange", "orange": "orange", "pink": "red", "red": "red", "lav": "green", "green": "green"}
TONE_ORDER = ["blue", "teal", "sky", "orange", "red", "green"]


def kpi_card(label: str, value: str, unit: str, periode: str, preuve: str, theme: str, tooltip: str, icon: str | None = None, tone: str | None = None) -> str:
    """Tuile d'indicateur du gabarit : valeur (22 px), libellé, sous-libellé, icône à droite sur fond pastel.
    La définition, la formule et le statut de preuve restent accessibles au survol (infobulle)."""
    ico = icon or C.THEME_ICON.get(theme, "monitoring")
    tip = escape(f"{tooltip} [{(preuve or '').split(' (')[0].upper()}]", quote=True)
    cls = f" kpi-{TONE_CLASS[tone]}" if tone in TONE_CLASS else ""
    sub = f'<div class="kpi-sub">{escape(periode)}</div>' if periode else ""
    u = f"<small>{escape(unit)}</small>" if unit else ""
    return (f'<div class="kpi{cls}" title="{tip}" tabindex="0" role="group" aria-label="{escape(label)} : {escape(value)} {escape(unit)} ({escape(periode)}). {tip}">'
            f'<div><div class="kpi-val">{value}{u}</div><div class="kpi-lab">{escape(label)}</div>{sub}</div>'
            f'<span class="msr kpi-ico" aria-hidden="true">{ico}</span></div>')


def _toned(cards: list[str], keep: bool = False) -> list[str]:
    """Teintes du gabarit attribuées par position (bleu, sarcelle, ciel, orange, rouge, vert), identiques sur toutes les pages ;
    keep=True conserve les teintes porteuses de sens (ex. niveaux de priorité)."""
    out = []
    for n, c in enumerate(cards):
        if keep and c.startswith('<div class="kpi kpi-'):
            out.append(c); continue
        out.append(re.sub(r'^<div class="kpi[^"]*"', f'<div class="kpi kpi-{TONE_ORDER[n % len(TONE_ORDER)]}"', c, count=1))
    return out


def kpi_column(cards: list[str], keep_tones: bool = False) -> None:
    """Colonne d'indicateurs du gabarit (col-kpi) : tuiles empilées, identique sur toutes les pages."""
    st.markdown('<div class="kpis">' + "".join(_toned(cards, keep_tones)) + "</div>", unsafe_allow_html=True)


def kpi_grid(cards: list[str], cols: int | None = None, stack: bool = False) -> None:
    """Rangée d'indicateurs (kpis-row du gabarit), réservée aux blocs secondaires à l'intérieur d'un panneau."""
    if stack:
        kpi_column(cards); return
    st.markdown('<div class="kpis-row">' + "".join(_toned(cards)) + "</div>", unsafe_allow_html=True)


kpi_row = kpi_column


def grid3(key: str, ratios=(1.05, 1.0)):
    """Disposition « grid-3 » du gabarit : colonne d'indicateurs (250–300 px) | colonne centrale | colonne carte / visuel principal."""
    with st.container(key=f"g3_{key}"):
        return st.columns([0.62, *ratios], gap="medium")


def grid(key: str, n: int = 2, ratios=None):
    """Grilles complémentaires du gabarit : grid-2, grid-3eq, grid-side."""
    with st.container(key=f"gr_{key}"):
        return st.columns(list(ratios) if ratios else n, gap="medium")


@contextmanager
def panel(key: str, title: str | None = None, sub: str | None = None):
    with st.container(key=f"pn_{key}"):
        if title:
            st.markdown(f'<div class="pn-title" role="heading" aria-level="3">{escape(title)}</div>', unsafe_allow_html=True)  # sous-titre volontairement omis : moins de texte
        yield


def source_text(ds_ids: list[str]) -> str:
    parts = []
    for i in ds_ids:
        d = C.DS[i]
        parts.append(f'<a href="{d["fiche"]}" target="_blank" rel="noopener" title="{escape(d["titre"])}">{i}</a> ({escape(d["producteur"])})')
    return " ; ".join(parts)


def viz_footer(*_args, **_kwargs) -> None:
    """Aucune ligne de source sous les visuels : sources, périodes, unités et limites sont regroupées dans « Détails »
    et dans la rubrique « Méthode & sources ». Conservé pour garder les appels documentés des pages."""
    return None


def plot(fig, key: str, height: int | None = None, is_map: bool = False) -> None:
    cfg = {"displaylogo": False, "modeBarButtonsToRemove": ["lasso2d", "select2d", "autoScale2d"], "responsive": True,
           "toImageButtonOptions": {"format": "png", "scale": 2, "filename": key}}
    if is_map:
        cfg["scrollZoom"] = True
    if height:
        fig.update_layout(height=height)
    fig = G.apply_theme(fig, is_dark())
    st.plotly_chart(fig, width="stretch", config=cfg, key=key)


def data_expander(df: pd.DataFrame, filename: str, label: str = "Voir les données", key: str | None = None, hide_index: bool = True) -> None:
    with st.expander(label, icon=":material/table:"):
        if df is None or df.empty:
            st.info("Aucune donnée dans ce périmètre.")
            return
        st.dataframe(df, hide_index=hide_index, width="stretch")
        st.download_button("Télécharger (CSV)", df.to_csv(index=False).encode("utf-8-sig"), file_name=f"{filename}.csv", mime="text/csv", key=key or f"dl_{filename}", icon=":material/download:")


def empty_state(msg: str = "Aucun résultat pour cette combinaison de filtres. Élargissez la sélection ou utilisez « Réinitialiser tous les filtres » dans le panneau Filtres.") -> None:
    st.info(msg, icon=":material/filter_alt_off:")


def nd_value(v, decimals: int = 0) -> str:
    return fmt_num(v, decimals, ND)
