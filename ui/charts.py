"""Graphiques Plotly. Règles : années manquantes visibles (aucune ligne ne traverse un trou), unités explicites, titres-messages."""
from __future__ import annotations
import math
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from core import config as C
from core.formatting import fmt_num, years_compact

FONT = "Century Gothic, CenturyGothic, AppleGothic, Questrial, sans-serif"  # police du géoportail national (analyse.geoportail.gouv.tg)
SEP = ", "  # séparateurs plotly : décimale « , » et milliers « espace »
GRID = "#EDF0F4"
PALETTE = [C.BLEU, C.VERT, C.ORANGE, C.OR, "#E86FA6", C.BLEU_CLAIR, "#8E7CE0", C.GRIS]


_DARK_MAP = {k.lower(): v for k, v in C.DARK_COLOR_MAP.items()}
_FONT_KEYS = {"font", "textfont", "insidetextfont", "outsidetextfont", "tickfont", "title"}


def _recolor(obj, dark_panel: str, in_font: bool = False):
    """Remplace récursivement les couleurs du thème clair par leurs équivalents sombres (sens conservé)."""
    if isinstance(obj, dict):
        return {k: _recolor(v, dark_panel, in_font or k in _FONT_KEYS) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_recolor(v, dark_panel, in_font) for v in obj]
    if isinstance(obj, str):
        lo = obj.lower()
        if lo in _DARK_MAP:
            return _DARK_MAP[lo]
        if lo in ("white", "#ffffff", "#fff") and not in_font:
            return dark_panel
        if lo.startswith("rgba(255,255,255"):
            return "rgba(22,31,41,0.88)"
    return obj


def apply_theme(fig: go.Figure, dark: bool) -> go.Figure:
    """Thème sombre des graphiques et de la carte ; le thème clair est le rendu par défaut des fonctions ci-dessous."""
    if not dark:
        return fig
    t = C.TOKENS["dark"]
    f = go.Figure(_recolor(fig.to_plotly_json(), t["panel"]))
    f.update_layout(paper_bgcolor=t["panel"], plot_bgcolor=t["panel"], font_color=t["text"], legend_font_color=t["text"], hoverlabel=dict(bgcolor=t["panel2"], font_color=t["text"], bordercolor=t["border"]))
    f.update_xaxes(tickfont_color=t["muted"], title_font_color=t["muted"]); f.update_yaxes(tickfont_color=t["muted"], title_font_color=t["muted"])
    if f.layout.title and f.layout.title.text:
        f.update_layout(title_font_color=t["title"])
    f.update_xaxes(gridcolor=t["grid"], linecolor=t["axis"], zerolinecolor=t["grid"], tickcolor=t["axis"])
    f.update_yaxes(gridcolor=t["grid"], linecolor=t["axis"], zerolinecolor=t["grid"], tickcolor=t["axis"])
    if f.layout.map and f.layout.map.style == "carto-positron":
        f.update_layout(map_style="carto-darkmatter")
    return f


def base(fig: go.Figure, title: str | None = None, height: int = 380, legend_bottom: bool = True, left_title: bool = True) -> go.Figure:
    if title:
        fig.update_layout(title=dict(text=title, x=0, xanchor="left", font=dict(size=14, color="#1E2A36", family=FONT)))
    else:  # ne jamais passer title=None : plotly.js afficherait « undefined »
        fig.update_layout(title=dict(text=""))
    fig.update_layout(
        font=dict(family=FONT, size=12.5, color="#1F2937"), separators=SEP, height=height, margin=dict(l=55, r=20, t=58 if title else 16, b=60 if legend_bottom else 36),
        plot_bgcolor="white", paper_bgcolor="white", hoverlabel=dict(font_family=FONT, bgcolor="white"),
        legend=dict(orientation="h", yanchor="top", y=-0.18, x=0, font=dict(size=11)) if legend_bottom else dict(),
    )
    fig.update_xaxes(showgrid=False, linecolor="#D1D5DB", ticks="", tickfont=dict(color="#4B5563"), title_font=dict(size=11.5, color="#6B7280"))
    fig.update_yaxes(gridcolor=GRID, zeroline=False, showline=False, tickfont=dict(color="#4B5563"), title_font=dict(size=11.5, color="#6B7280"))
    fig.update_traces(selector=dict(type="bar"), marker_cornerradius=4)
    return fig


def _full_years(years, lo=None, hi=None):
    ys = [int(y) for y in years]
    lo = int(lo if lo is not None else min(ys)); hi = int(hi if hi is not None else max(ys))
    return list(range(lo, hi + 1))


def add_missing_bands(fig, present, full, label="n.d."):
    """Bandes grisées sur les années sans observation à l'intérieur de la plage affichée."""
    missing = [y for y in full if y not in present and min(present) < y < max(present)] if present else []
    if not missing:
        return
    groups, start, prev = [], missing[0], missing[0]
    for y in missing[1:] + [None]:
        if y is not None and y == prev + 1:
            prev = y
            continue
        groups.append((start, prev))
        if y is not None:
            start = prev = y
    for a, b in groups:
        fig.add_vrect(x0=a - 0.5, x1=b + 0.5, fillcolor="#F3F4F6", opacity=0.9, line_width=0, layer="below",
                      annotation_text=label if (b - a) < 2 else f"{label} ({a}–{b})", annotation_position="top", annotation_font=dict(size=10, color=C.GRIS))


def timeseries(series: dict[str, pd.Series], colors: dict[str, str], unit: str, title: str | None = None, year_range: tuple | None = None, height: int = 380,
               ruptures: list | None = None, kind: str = "line", hatch: set | None = None, ytitle: str | None = None, y0: bool = False) -> go.Figure:
    """Une ou plusieurs séries ; les années absentes restent vides (pas d'interpolation, pas de ligne continue trompeuse)."""
    fig = go.Figure()
    all_years = sorted({int(y) for s in series.values() for y in s.dropna().index})
    lo, hi = (year_range if year_range else (min(all_years), max(all_years))) if all_years else (0, 0)
    full = _full_years(all_years or [0], lo, hi)
    present = set()
    symbols = ["circle", "square", "diamond", "triangle-up", "cross", "x"]
    for i, (name, s) in enumerate(series.items()):
        s = s.dropna()
        s = s[(s.index >= lo) & (s.index <= hi)]
        present |= set(map(int, s.index))
        col = colors.get(name, C.BLEU)
        yy = s.reindex(full)
        if kind == "bar":
            fig.add_bar(x=[int(y) for y in s.index], y=s.values, name=name, marker=dict(color=col, pattern_shape="/" if (hatch and name in hatch) else "", line=dict(color=col, width=1)),
                        hovertemplate=f"<b>%{{x}}</b><br>{name} : %{{y:,.1f}} {unit}<extra></extra>")
        else:
            fig.add_scatter(x=full, y=yy.values, mode="lines+markers", name=name, connectgaps=False, line=dict(color=col, width=2.6),
                            marker=dict(size=8, color=col, symbol=symbols[i % len(symbols)], line=dict(color="white", width=1)),
                            hovertemplate=f"<b>%{{x}}</b><br>{name} : %{{y:,.2f}} {unit}<extra></extra>")
    add_missing_bands(fig, present, full)
    for (yr, txt) in (ruptures or []):
        if lo <= yr <= hi:
            fig.add_vline(x=yr, line_dash="dot", line_color=C.GRIS, line_width=1)
            fig.add_annotation(x=yr, y=1.0, yref="paper", text="rupture ?", showarrow=False, font=dict(size=10, color=C.GRIS), yanchor="bottom", hovertext=txt)
    base(fig, title, height, legend_bottom=len(series) > 1)
    fig.update_xaxes(dtick=1 if len(full) <= 16 else 2, range=[lo - 0.6, hi + 0.6])
    fig.update_yaxes(title_text=ytitle or unit, rangemode="tozero" if y0 else "normal")
    if kind == "bar":
        fig.update_layout(barmode="group")
    return fig


def bars_vote_exec(vote: pd.Series, exe: pd.Series, year_range) -> go.Figure:
    lo, hi = year_range
    v = vote[(vote.index >= lo) & (vote.index <= hi)]; e = exe[(exe.index >= lo) & (exe.index <= hi)]
    fig = go.Figure()
    fig.add_bar(x=v.index, y=v.values / 1000, name="Voté", marker=dict(color=C.BLEU_CLAIR),
                hovertemplate="<b>%{x}</b><br>Voté : %{y:,.2f} Md FCFA (hyp.)<extra></extra>")
    fig.add_bar(x=e.index, y=e.values / 1000, name="Exécuté", marker=dict(color=C.BLEU),
                text=[fmt_num(x / 1000, 1) for x in e.values], textposition="outside", textfont=dict(size=11), cliponaxis=False, hovertemplate="<b>%{x}</b><br>Exécuté : %{y:,.2f} Md FCFA (hyp.)<extra></extra>")
    base(fig, None, 380)
    fig.update_layout(barmode="group", bargap=0.25)
    fig.update_xaxes(dtick=1); fig.update_yaxes(title_text="Milliards de FCFA (hyp.)", rangemode="tozero")
    return fig


def region_bar(counts: pd.Series, title: str | None = None) -> go.Figure:
    c = counts.sort_values()
    total = counts.sum()
    fig = go.Figure(go.Bar(y=c.index, x=c.values, orientation="h", marker=dict(color=C.BLEU), width=0.62,
                           text=[f"{int(v)}  ({v / total * 100:.0f} %)".replace(".", ",") for v in c.values], textposition="outside", cliponaxis=False,
                           textfont=dict(size=12, color="#1E2A36"), hovertemplate="<b>%{y}</b><br>%{x} établissements<extra></extra>"))
    base(fig, title, 300, legend_bottom=False)
    fig.update_layout(margin=dict(l=80, r=80, t=46 if title else 10, b=30))
    fig.update_xaxes(range=[0, max(c.values) * 1.3 if len(c) else 1], showgrid=True, gridcolor=GRID, griddash="dot"); fig.update_yaxes(gridcolor="rgba(0,0,0,0)")
    return fig


def hbar(values: pd.Series, unit: str = "", height: int = 320, color: str | None = None, thresholds: tuple | None = None, decimals: int = 1, xmax: float | None = None) -> go.Figure:
    """Barres horizontales triées avec valeur en bout de barre ; couleurs par seuils (bas = rouge, moyen = ambre, haut = bleu) si demandés."""
    v = values.dropna().sort_values()
    if thresholds:
        lo, hi = thresholds
        cols = [C.ROUGE if x < lo else (C.OR if x < hi else C.BLEU) for x in v.values]
    else:
        cols = color or C.BLEU
    fig = go.Figure(go.Bar(y=[str(i) for i in v.index], x=v.values, orientation="h", marker=dict(color=cols), width=0.64, cliponaxis=False,
                           text=[f"{fmt_num(x, decimals)}{(' ' + unit) if unit else ''}" for x in v.values], textposition="outside", textfont=dict(size=12, color="#1E2A36"),
                           hovertemplate="<b>%{y}</b><br>%{x:,.2f} " + unit + "<extra></extra>"))
    base(fig, None, height, legend_bottom=False)
    top = xmax or (float(v.max()) * 1.22 if len(v) else 1)
    fig.update_layout(margin=dict(l=10, r=60, t=10, b=30))
    fig.update_xaxes(range=[0, top], showgrid=True, gridcolor=GRID, griddash="dot", ticksuffix=f" {unit}" if unit == "%" else "")
    fig.update_yaxes(gridcolor="rgba(0,0,0,0)", automargin=True)
    return fig


def donut(labels: list[str], values: list[float], colors: list[str] | None = None, center: str = "", center_sub: str = "", height: int = 300) -> go.Figure:
    """Anneau avec pourcentages sur les secteurs et chiffre clé au centre."""
    fig = go.Figure(go.Pie(labels=labels, values=values, hole=0.58, sort=False, direction="clockwise", marker=dict(colors=colors or PALETTE[:len(labels)], line=dict(color="white", width=3)),
                           texttemplate="%{percent:.0%}", textposition="inside", insidetextfont=dict(color="white", size=13, family=FONT), textfont=dict(color="white", size=13),
                           hovertemplate="<b>%{label}</b><br>%{value:,.0f} (%{percent:.1%})<extra></extra>"))
    if center:
        fig.add_annotation(text=f"<b>{center}</b>" + (f"<br><span style='font-size:12px;color:#6B7280'>{center_sub}</span>" if center_sub else ""), x=0.5, y=0.5, showarrow=False,
                           font=dict(size=22, color="#0F1B2A", family=FONT))
    fig.update_layout(height=height, margin=dict(l=10, r=10, t=10, b=10), font=dict(family=FONT, size=12.5, color="#1F2937"), separators=SEP,
                      paper_bgcolor="white", plot_bgcolor="white", legend=dict(orientation="h", yanchor="top", y=-0.02, x=0.5, xanchor="center", font=dict(size=12)),
                      hoverlabel=dict(font_family=FONT, bgcolor="white"))
    return fig


def pareto(table: pd.DataFrame, title: str | None = None) -> go.Figure:
    fig = go.Figure()
    fig.add_bar(x=table.index, y=table.n, name="Établissements", marker=dict(color=C.BLEU), hovertemplate="<b>%{x}</b><br>%{y} établissements<extra></extra>")
    fig.add_scatter(x=table.index, y=table.cumul_pct, name="% cumulé", yaxis="y2", mode="lines+markers", line=dict(color=C.GRIS, width=2), marker=dict(size=5),
                    hovertemplate="<b>%{x}</b><br>cumul : %{y:.1f} %<extra></extra>")
    k80 = int((table.cumul_pct.shift(1).fillna(0) < 80).sum())
    fig.add_hline(y=80, yref="y2", line_dash="dash", line_color=C.GRIS, line_width=1)
    base(fig, title, 400)
    fig.update_layout(yaxis2=dict(overlaying="y", side="right", range=[0, 105], tickvals=[0, 20, 40, 60, 80, 100], title="% cumulé des établissements", showgrid=False, ticksuffix=" %"), margin=dict(l=55, r=60, t=46 if title else 15, b=110))
    fig.update_yaxes(title_text="Nombre d'établissements", selector=dict(overlaying=None)); fig.update_xaxes(tickangle=-60)
    fig.add_annotation(x=table.index[min(k80, len(table) - 1) - 0] if len(table) else None, y=80, yref="y2", text=f"80 % atteints avec {k80} territoire(s)", showarrow=True, arrowhead=2, ax=70, ay=-40, font=dict(size=11, color=C.GRIS))
    return fig


def stacked_share(df: pd.DataFrame, cat: str, by: str, order: list | None = None, title: str | None = None, height: int = 340) -> go.Figure:
    ct = pd.crosstab(df[by], df[cat], normalize="index") * 100
    cnt = pd.crosstab(df[by], df[cat])
    cats = list(ct.columns)
    palette = PALETTE
    fig = go.Figure()
    for i, c in enumerate(cats):
        nr = str(c).startswith("Non renseigné")
        fig.add_bar(y=ct.index, x=ct[c], orientation="h", name=str(c), marker=dict(color="#E5E7EB" if nr else palette[i % len(palette)], pattern_shape="/" if nr else "", line=dict(color="#9CA3AF" if nr else "white", width=0.8)),
                    customdata=cnt[c].values, hovertemplate="<b>%{y}</b><br>" + str(c) + " : %{customdata} (%{x:.1f} %)<extra></extra>")
    base(fig, title, height)
    fig.update_layout(barmode="stack"); fig.update_xaxes(title_text="% des établissements du territoire", range=[0, 100], ticksuffix=" %"); fig.update_yaxes(gridcolor="white", categoryorder="array", categoryarray=order or list(ct.index)[::-1])
    return fig


def _zoom(lat, lon, w=820, h=520):
    lat = np.asarray(lat, float); lon = np.asarray(lon, float)
    if len(lat) == 0:
        return 6.3, dict(lat=8.6, lon=1.0)
    dlat = max(lat.max() - lat.min(), 0.05); dlon = max(lon.max() - lon.min(), 0.05)
    z = min(math.log2(w / 512 * 360 / (dlon * 1.35)), math.log2(h / 512 * 170 / (dlat * 1.6)))
    return float(min(max(z, 5.0), 12.0)), dict(lat=float((lat.max() + lat.min()) / 2), lon=float((lon.max() + lon.min()) / 2))


MAP_STYLES = {"Clair": "carto-positron", "Sombre": "carto-darkmatter", "OSM": "open-street-map", "Sans fond": "white-bg"}
MAP_ATTRIBUTION = {"carto-positron": "Fond de carte © OpenStreetMap contributors, © CARTO", "carto-darkmatter": "Fond de carte © OpenStreetMap contributors, © CARTO",
                   "open-street-map": "Fond de carte © OpenStreetMap contributors",
                   "white-bg": "Aucun fond de carte (points seuls, coordonnées WGS84 publiées)"}
TOGO_VIEW = dict(lat=8.55, lon=0.95)


def map_points(df: pd.DataFrame, color_by: str = "region_nom_bdd", height: int = 520, style: str = "carto-positron", cluster: bool = True, national_view: bool = False) -> go.Figure:
    """Établissements géolocalisés (coordonnées publiées, aucune correction ni géocodage). Regroupement optionnel des points proches."""
    fig = go.Figure()
    if color_by == "region_nom_bdd":
        groups = [(g, df[df[color_by] == g], C.REGION_COLORS.get(g, C.GRIS)) for g in C.REGION_ORDER if g in set(df[color_by])]
    else:
        pal = PALETTE
        groups = [(g, d, pal[i % len(pal)]) for i, (g, d) in enumerate(df.groupby(color_by))]
    for g, d, col in groups:
        txt = ("<b>" + d.etab_nom.astype(str) + "</b><br>Commune : " + d.commune_nom_bdd + "<br>Préfecture : " + d.prefecture_nom_bdd + " · Région : " + d.region_nom_bdd
               + "<br>Catégorie : " + d.categorie + "<br>Statut d'activité : " + d.statut_activite
               + "<br>Année de création : " + d.annee_creation.map(lambda v: "n.d." if pd.isna(v) else str(int(v))))
        fig.add_trace(go.Scattermap(lat=d.lat, lon=d.lon, mode="markers", name=f"{g} ({len(d)})", marker=dict(size=11, color=col, opacity=0.9), text=txt, hoverinfo="text",
                                    cluster=dict(enabled=cluster, color=col, opacity=0.78, maxzoom=11, size=[16, 22, 30], step=[5, 20])))
    if national_view or df.empty:
        z, ctr = 6.05, TOGO_VIEW
    else:
        z, ctr = _zoom(df.lat, df.lon)
    fig.update_layout(map=dict(style=style, center=ctr, zoom=z), height=height, margin=dict(l=0, r=0, t=0, b=0), font=dict(family=FONT), separators=SEP,
                      legend=dict(orientation="v", yanchor="top", y=0.98, xanchor="left", x=0.01, bgcolor="rgba(255,255,255,0.88)", font=dict(size=11), title=dict(text="")),
                      hoverlabel=dict(font_family=FONT, bgcolor="white", align="left"))
    return fig


def map_aggregate(df: pd.DataFrame, height: int = 520, style: str = "carto-positron") -> go.Figure:
    g = df.groupby("prefecture_nom_bdd").agg(n=("etab_id", "size"), lat=("lat", "mean"), lon=("lon", "mean"), region=("region_nom_bdd", "first")).reset_index()
    sizes = 10 + 5.5 * np.sqrt(g.n)
    shares = g.n / max(len(df), 1) * 100
    fig = go.Figure(go.Scattermap(lat=g.lat, lon=g.lon, mode="markers+text", text=[f"{n}" for n in g.n], textposition="middle center", textfont=dict(size=10, color="white"),
                                  marker=dict(size=sizes, color=g.n, colorscale=[[0, C.BLEU_CLAIR], [1, C.BLEU]], opacity=0.8, showscale=True, colorbar=dict(title="Établissements", thickness=12, len=0.5)),
                                  hovertext=[f"<b>{p}</b> ({r})<br>{n} établissements ({s:.1f} % du périmètre)<br>Position : centre moyen des établissements (pas un centroïde administratif)" for p, r, n, s in zip(g.prefecture_nom_bdd, g.region, g.n, shares)], hoverinfo="text"))
    z, ctr = _zoom(df.lat, df.lon)
    fig.update_layout(map=dict(style=style, center=ctr, zoom=z), height=height, margin=dict(l=0, r=0, t=0, b=0), font=dict(family=FONT), separators=SEP, showlegend=False)
    return fig


def es_stacked(df: pd.DataFrame) -> go.Figure:
    order = df.groupby("ville").nombre.sum().sort_values().index.tolist()
    fig = go.Figure()
    combos = [("Université", "Public", C.BLEU, ""), ("Université", "Privé", C.BLEU, "/"), ("Établissement (hors université)", "Public", C.VERT, ""), ("Établissement (hors université)", "Privé", C.VERT, "/")]
    for t, s, col, pat in combos:
        d = df[(df.type == t) & (df.statut == s)].set_index("ville").nombre.reindex(order).fillna(0)
        fig.add_bar(y=order, x=d.values, orientation="h", name=f"{'Université' if t.startswith('Univ') else 'Établissement'} {s.lower()}", marker=dict(color=col, line=dict(color=col, width=1.2), pattern=dict(shape=pat, fgcolor=col, bgcolor="white", size=6)) if pat else dict(color=col, line=dict(color=col, width=1.2)),
                    hovertemplate="<b>%{y}</b><br>%{x} " + f"({t}, {s})<extra></extra>")
    for i, v in enumerate(df.groupby("ville").nombre.sum().reindex(order).values):
        fig.add_annotation(x=v, y=order[i], text=f" {int(v)}", showarrow=False, xanchor="left", font=dict(size=11))
    base(fig, None, 400); fig.update_layout(barmode="stack", margin=dict(l=70, r=30, t=20, b=110), legend=dict(orientation="h", yanchor="top", y=-0.25, x=0)); fig.update_xaxes(title_text="Établissements ayant fonctionné en 2018"); fig.update_yaxes(gridcolor="white")
    return fig


def chomage_obs(s: pd.Series, height: int = 400) -> go.Figure:
    s = s.dropna()
    fig = go.Figure()
    fig.add_scatter(x=s.index, y=s.values, mode="markers+text", marker=dict(size=13, color=C.ROUGE, line=dict(color="white", width=1.5)), text=[f"{fmt_num(v, 1)} %" for v in s.values],
                    textposition="top center", name="Observation", hovertemplate="<b>%{x}</b><br>%{y:.3f} % (observation)<extra></extra>")
    for x_, y_ in zip(s.index, s.values):
        fig.add_shape(type="line", x0=x_, x1=x_, y0=0, y1=y_, line=dict(color=C.ROUGE, width=1.5, dash="dot"))
    for a, b in zip(s.index[:-1], s.index[1:]):
        if b - a > 1:
            # Années manquantes : bande grisée + libellé court (« n.d. ») qui ne se chevauche pas
            fig.add_vrect(x0=a + 0.5, x1=b - 0.5, fillcolor="rgba(120,120,120,0.10)", line_width=0, layer="below")
            fig.add_annotation(x=(a + b) / 2, y=0, yanchor="bottom", text="n.d.", showarrow=False, font=dict(size=9, color=C.GRIS),
                               hovertext=f"{b - a - 1} année(s) sans donnée ({a + 1}–{b - 1})" if b - a > 2 else f"Année {a + 1} sans donnée")
    base(fig, None, height, legend_bottom=False)
    fig.update_xaxes(dtick=2, range=[s.index.min() - 1, s.index.max() + 1]); fig.update_yaxes(title_text="%", range=[0, max(s.values) * 1.2])
    return fig


def scatter_years(x: pd.Series, y: pd.Series, xlabel: str, ylabel: str, color: str, stat_text: str) -> go.Figure:
    d = pd.concat([x.rename("x"), y.rename("y")], axis=1).dropna()
    fig = go.Figure(go.Scatter(x=d.x, y=d.y, mode="markers+text", text=[str(int(i)) for i in d.index], textposition="top right", marker=dict(size=11, color=color, line=dict(color="white", width=1)),
                               hovertemplate="<b>%{text}</b><br>" + xlabel + " : %{x:,.2f}<br>" + ylabel + " : %{y:,.2f}<extra></extra>"))
    base(fig, None, 340, legend_bottom=False)
    fig.update_xaxes(title_text=xlabel, showgrid=True, gridcolor=GRID); fig.update_yaxes(title_text=ylabel)
    fig.add_annotation(xref="paper", yref="paper", x=0.01, y=0.99, text=stat_text, showarrow=False, align="left", bgcolor="#F3F4F6", bordercolor="#D1D5DB", font=dict(size=11), xanchor="left", yanchor="top")
    return fig


DIM_COLORS = {"Dynamique de formation": (C.VERT, ""), "Capacité": (C.BLEU, ""), "Financement": (C.OR, ""), "Insertion": ("#E57373", "/")}


def iafe_scenarios(rows: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Barres du scénario A, marqueurs B et C1, intervalle P5–P95 (poids aléatoires)."""
    r = rows.sort_values("annee")
    yrs = [str(int(a)) for a in r.annee]
    fig = go.Figure()
    fig.add_bar(x=yrs, y=r.iafe_A, name="A — poids égaux (Min-Max)", marker=dict(color=C.VERT), text=[fmt_num(v, 1) for v in r.iafe_A], textposition="inside", insidetextfont=dict(color="white", size=14),
                error_y=dict(type="data", symmetric=False, array=(r.iafe_MC_P95 - r.iafe_A).values, arrayminus=(r.iafe_A - r.iafe_MC_P5).values, color="#374151", thickness=1.5, width=7),
                hovertemplate="<b>%{x}</b><br>Scénario A : %{y:.1f}<extra></extra>")
    fig.add_scatter(x=yrs, y=r.iafe_B, mode="markers", name="B — poids experts", marker=dict(symbol="diamond", size=13, color="white", line=dict(color=C.BLEU, width=2)), hovertemplate="<b>%{x}</b><br>Scénario B : %{y:.1f}<extra></extra>")
    fig.add_scatter(x=yrs, y=r.iafe_C1, mode="markers", name="C1 — z-score", marker=dict(symbol="triangle-up", size=12, color=C.OR, line=dict(color="#8B6508", width=1.5)), hovertemplate="<b>%{x}</b><br>Scénario C1 : %{y:.1f}<extra></extra>")
    base(fig, title, 400)
    fig.update_yaxes(title_text="Score relatif à l'historique (0–100)", range=[0, 100]); fig.update_xaxes(type="category")
    return fig


def iafe_contrib(contrib: pd.DataFrame, title: str | None = None) -> go.Figure:
    """Barres empilées des contributions (points d'IAFE) par année comparable.

    Correctif : l'ancienne version plaçait les barres sur un axe numérique avec une plage et une largeur de barre
    imposées ; selon le contexte de rendu, l'axe était recalculé et les barres sortaient du cadre (graphique vide,
    seuls les totaux restaient visibles). L'axe est désormais catégoriel (une catégorie par année observée), sans
    plage ni largeur imposées : aucune observation ne peut sortir de l'échelle. Une dimension non disponible une
    année donnée (NaN) n'est pas tracée et apparaît « n.d. » dans l'infobulle, au lieu d'un faux zéro.
    """
    fig = go.Figure()
    yrs = [str(int(a)) for a in contrib.index]
    for d in [c for c in DIM_COLORS if c in contrib.columns]:
        col, pat = DIM_COLORS[d]
        vals = contrib[d]
        marker = dict(color=col, line=dict(color="white", width=1))
        if pat:
            marker["pattern"] = dict(shape=pat, fgcolor="#FFFFFF", bgcolor=col, size=6)
        fig.add_bar(x=yrs, y=vals.values, name=d, marker=marker, text=[fmt_num(v, 1) if (v == v and v >= 4) else "" for v in vals.values], textposition="inside",
                    # texte foncé sur les segments hachurés (le blanc s'y confond avec les hachures)
                    insidetextfont=dict(color="#2B0B0B" if pat else "white", size=12, weight=700 if pat else 400), customdata=[("n.d." if v != v else fmt_num(v, 1)) for v in vals.values],
                    hovertemplate="<b>%{x}</b><br>" + d + " : %{customdata} points<extra></extra>")
    tot = contrib.sum(axis=1, min_count=1)
    top = float(np.nanmax(tot.values)) if len(tot) else 0.0
    fig.add_scatter(x=yrs, y=tot.values, mode="text", text=[f"<b>{fmt_num(t, 1)}</b>" for t in tot.values], textposition="top center", showlegend=False, hoverinfo="skip",
                    textfont=dict(size=13))
    base(fig, title, 400); fig.update_layout(barmode="stack", bargap=0.45)
    fig.update_yaxes(title_text="Points d'IAFE (somme des contributions)", range=[0, max(100.0, top * 1.12)])
    fig.update_xaxes(type="category", categoryorder="array", categoryarray=yrs)
    return fig


def terr_scores(df: pd.DataFrame, label_col: str, title: str | None = None, height: int = 340) -> go.Figure:
    d = df.sort_values("score_A")
    fig = go.Figure()
    fig.add_bar(y=d[label_col], x=d.score_A, orientation="h", name="Scénario A (poids égaux)", marker=dict(color=C.BLEU_CLAIR),
                error_x=dict(type="data", symmetric=False, array=(d.P95 - d.score_A).clip(lower=0).values, arrayminus=(d.score_A - d.P5).clip(lower=0).values, color="#374151", thickness=1.2, width=5) if "P5" in d else None,
                text=[f"{fmt_num(v, 0)} (n={int(n)})" for v, n in zip(d.score_A, d.n_etab)], textposition="inside", insidetextanchor="start",
                hovertemplate="<b>%{y}</b><br>Score A : %{x:.1f}<extra></extra>")
    fig.add_scatter(y=d[label_col], x=d.score_B, mode="markers", name="Scénario B (poids experts)", marker=dict(symbol="diamond", size=11, color=C.ORANGE, line=dict(color="white", width=1.5)), hovertemplate="<b>%{y}</b><br>Scénario B : %{x:.1f}<extra></extra>")
    base(fig, title, height + 40); fig.update_layout(margin=dict(l=70, r=20, t=58, b=120)); fig.update_xaxes(title_text="Score de capacité observée (0–100) ; barres d'erreur = P5–P95", range=[0, 100]); fig.update_yaxes(gridcolor="white")
    fig.update_layout(legend=dict(orientation="h", yanchor="top", y=-0.32, x=0))
    return fig
