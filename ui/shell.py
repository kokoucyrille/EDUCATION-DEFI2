"""Coque de l'application : barre latérale (marque + navigation + sources), bandeau institutionnel bleu
(logo du ministère, bouton thème, bouton Filtres), bandeau de page avec bouton « Détails », filtres actifs,
bandeau de recommandation et panneau global de filtres."""
from __future__ import annotations
from html import escape
import streamlit as st
from core import config as C
from core import filters_logic as FL
from ui import filters as Fl
from ui.theme import b64, is_dark


def msr(name: str, extra: str = "") -> str:
    return f'<span class="msr" aria-hidden="true" {extra}>{name}</span>'


def _img(path) -> str:
    return f"data:image/png;base64,{b64(str(path))}"


# ------------------------------------------------------------------ barre latérale
def sidebar() -> None:
    with st.sidebar:
        st.markdown(f'<div class="sb-brand"><img src="{_img(C.LOGO_MEN)}" alt="Logo du {C.MIN_NAME_MEN}">'
                    f'<div><span class="n">{C.APP_NAME}</span><span class="s">{escape(C.APP_TAGLINE)}</span></div></div>', unsafe_allow_html=True)


# ------------------------------------------------------------------ bandeau institutionnel
def _toggle_filters():
    st.session_state["show_filters"] = not st.session_state.get("show_filters", False)


def _close_filters():
    st.session_state["show_filters"] = False


def _toggle_dark():
    st.session_state["f_dark"] = not st.session_state.get("f_dark", False)


def topbar() -> None:
    """Bandeau institutionnel : emblème centré dans sa pastille, séparateur, nom du ministère puis champs couverts."""
    n_active = len(FL.active_items(st.session_state))
    with st.container(key="topbar"):
        c0, c1, c2 = st.columns([10, 0.62, 1.5], vertical_alignment="center", gap="small")
        domains = "".join(f'<span>{escape(d)}</span>' for d in C.HEADER_SUB.split(" · "))
        c0.markdown(f'<div class="tb-brand" role="banner"><span class="tb-logo"><img src="{_img(C.LOGO_EMBLEME)}" alt="Emblème de la République togolaise"></span>'
                    f'<span class="tb-sep" aria-hidden="true"></span>'
                    f'<div class="tb-txt"><div class="t1">{C.MIN_NAME_MEN}</div><div class="t2">{domains}</div></div></div>', unsafe_allow_html=True)
        with c1:
            st.button("", icon=":material/light_mode:" if is_dark() else ":material/dark_mode:", key="btn_theme", on_click=_toggle_dark,
                      help="Passer au thème clair" if is_dark() else "Passer au thème sombre")
        with c2:
            st.button(f"Filtres ({n_active})" if n_active else "Filtres", icon=":material/tune:", key="btn_filters", on_click=_toggle_filters,
                      type="primary" if st.session_state.get("show_filters") else "secondary", width="stretch", help="Filtres globaux (conservés entre les pages)")


# ------------------------------------------------------------------ bandeau de page + « Détails »
def _details_dialog(title: str, sections: list[tuple[str, str]]):
    @st.dialog(title, width="large")
    def _show():
        for head, body in sections:
            st.markdown(f"### {head}")
            st.markdown(body, unsafe_allow_html=True)
    _show()


# ------------------------------------------------------------------ rubriques et sous-pages
def _sub_key(sec: str) -> str:
    return f"sub_{sec}"


def _keep_sub(sec: str):
    v = st.session_state.get(_sub_key(sec))
    if v:  # un second clic sur l'onglet actif ne le désélectionne pas
        st.session_state[f"_{_sub_key(sec)}"] = v


def section(sec: str) -> str:
    """Sous-page active d'une rubrique ; le sélecteur lui-même est dessiné dans le bandeau de page."""
    subs = next(x[4] for x in C.SECTIONS if x[0] == sec)
    cur = st.session_state.get(f"_{_sub_key(sec)}") or subs[0][0]
    st.session_state["_subnav"] = (sec, subs, cur)
    return cur


def go_to(page_key: str) -> None:
    """Ouvre la rubrique contenant la sous-page demandée, sur cette sous-page."""
    sec = C.SECTION_OF[page_key]
    st.session_state[f"_{_sub_key(sec)}"] = page_key
    pages = st.session_state.get("_pages", {})
    if sec in pages:
        st.switch_page(pages[sec])


def _subnav(page: str) -> None:
    nav = st.session_state.pop("_subnav", None)
    if not nav or len(nav[1]) < 2 or page not in dict(nav[1]):
        return
    sec, subs, cur = nav
    labels = dict(subs)
    st.session_state[_sub_key(sec)] = cur
    st.segmented_control("Sous-rubrique", list(labels), format_func=labels.get, key=_sub_key(sec), on_change=_keep_sub, args=(sec,), label_visibility="collapsed")


def banner(page: str, subtitle: str | None, details: tuple[str, list[tuple[str, str]]] | None, theme: str = "neutre", title: str | None = None) -> None:
    """Bandeau de page : sous-rubriques (s'il y en a), titre, sous-titre court et bouton « Détails » (contexte, méthode, limites)."""
    with st.container(key="banner"):
        a, b = st.columns([8.2, 1.35], vertical_alignment="center")
        a.markdown(f'<div class="bn-title" role="heading" aria-level="1">{escape(title or C.PAGE_TITLE[page])}</div><div class="bn-sub">{escape(subtitle or C.MIN_NAME_MEN)}</div>', unsafe_allow_html=True)
        if details and b.button("Détails", icon=":material/info:", key=f"det_{page}", type="primary", help="Contexte, résultats, méthode, sources, limites et actions suggérées"):
            _details_dialog(*details)
        _subnav(page)


def scope_bar(page: str, extra: str | None = None) -> None:
    """Affiche uniquement les filtres actifs (rien quand aucun filtre n'est posé)."""
    s = st.session_state
    groups = FL.SCOPE[page]["applies"]
    on = FL.active_items(s, groups)
    if page == "superieur":
        on = [it for it in on if it[0] not in ("g_pref", "g_com")]
    off = FL.inactive_for_page(s, page)
    if not on and not off:
        return
    parts = [f'<span class="pill on" title="Filtre appliqué">{msr("filter_alt")}{escape(l)} : {escape(v)}</span>' for _, l, v in on]
    if extra and on:
        parts.insert(0, f'<span class="pill">{escape(extra)}</span>')
    parts += [f'<span class="pill off" title="Ce filtre ne s\'applique pas aux indicateurs de cette page">{msr("filter_alt_off")}{escape(l)} : sans effet ici</span>' for _, l, _ in off]
    st.markdown(f'<div class="scope" role="status">{"".join(parts)}</div>', unsafe_allow_html=True)


def reco_banner(text_html: str, key: str = "reco") -> None:
    """Bandeau « Recommandation » (cloche) avec le bouton de téléchargement du rapport PDF."""
    with st.container(key=key):
        a, b = st.columns([8.5, 1.5], vertical_alignment="center")
        a.markdown(f'<div class="reco"><div class="bell">{msr("notifications")}</div><div><div class="k">Recommandation</div><div class="t">{text_html}</div></div></div>', unsafe_allow_html=True)
        if C.REPORT_PDF.exists():
            b.download_button("Rapport PDF", C.REPORT_PDF.read_bytes(), file_name=C.REPORT_PDF.name, mime="application/pdf", icon=":material/picture_as_pdf:", key=f"dl_pdf_{key}", width="stretch")


# ------------------------------------------------------------------ panneau global des filtres
def filter_panel(et, es) -> None:
    if not st.session_state.get("show_filters"):
        return
    with st.container(key="filterpanel"):
        with st.container(key="fp_header"):
            h1, h2, h3 = st.columns([6, 1.35, 0.5], vertical_alignment="center")
            count = len(FL.active_items(st.session_state))
            label = "Aucun filtre actif" if count == 0 else f"{count} filtre{'s' if count != 1 else ''} actif{'s' if count != 1 else ''}"
            h1.markdown(f'<div class="fp-title">Filtres <span>{label}</span></div>', unsafe_allow_html=True)
            Fl.reset_button(FL.ALL_KEYS, where=h2, btn_key="reset_all", label="Tout effacer", defaults={FL.YEARS: FL.YEAR_BOUNDS})
            h3.button("", icon=":material/close:", key="fp_close", on_click=_close_filters, help="Fermer les filtres")
        st.markdown(
            '<div class="fp-note">Les changements s’appliquent immédiatement. '
            'Les filtres ne modifient que les indicateurs qui disposent de la dimension choisie.</div>',
            unsafe_allow_html=True,
        )

        with st.container(key="fp_grid"):
            territory, offer, higher_ed, years = st.columns([1.1, 1.25, 1, 0.9], gap="medium")
            with territory:
                st.markdown('<div class="fp-sec">Territoire</div>', unsafe_allow_html=True)
                reg = Fl.p_multiselect("Région", [r for r in C.REGION_ORDER if r in set(et.region_nom_bdd)], "g_reg")
                d = et[et.region_nom_bdd.isin(reg)] if reg else et
                pref = Fl.p_multiselect("Préfecture", sorted(d.prefecture_nom_bdd.unique()), "g_pref")
                d = d[d.prefecture_nom_bdd.isin(pref)] if pref else d
                Fl.p_multiselect("Commune", sorted(d.commune_nom_bdd.unique()), "g_com")

            with offer:
                st.markdown('<div class="fp-sec">Offre technique</div>', unsafe_allow_html=True)
                Fl.p_multiselect("Catégorie de formation", sorted(et.categorie.unique()), "g_cat")
                Fl.p_multiselect("Statut d'activité", sorted(et.statut_activite.unique()), "g_stat")
                Fl.p_multiselect("Assainissement", sorted(et.assainissement.unique()), "g_assain")
                Fl.p_multiselect("Période de création", FL.PERIODES_CREATION, "g_per")

            with higher_ed:
                st.markdown('<div class="fp-sec">Enseignement supérieur</div>', unsafe_allow_html=True)
                Fl.p_multiselect("Type d'établissement", sorted(es.type.unique()), "g_es_type")
                Fl.p_multiselect("Statut public/privé", sorted(es.statut.unique()), "g_es_stat")

            with years:
                st.markdown('<div class="fp-sec">Période</div>', unsafe_allow_html=True)
                Fl.p_slider("Années", FL.YEAR_BOUNDS[0], FL.YEAR_BOUNDS[1], FL.YEARS)
