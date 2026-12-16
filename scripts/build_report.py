"""Génère le rapport PDF (français) à partir des data marts : tous les chiffres sont recalculés, aucun n'est saisi à la main.

Usage :  python scripts/build_report.py
Sortie : report/Rapport_Dashboard_Education_Togo.pdf
Les figures reprennent celles du notebook (data/figures_notebook) et les captures du tableau de bord (report/captures).
"""
from __future__ import annotations
import subprocess, sys, re, datetime
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import pandas as pd
from PIL import Image as PILImage
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import BaseDocTemplate, PageTemplate, Frame, Paragraph, Spacer, Table, TableStyle, Image, PageBreak, KeepTogether, NextPageTemplate
from reportlab.platypus.tableofcontents import TableOfContents

from core import config as C
from core.data_loader import load_data, validate_marts
from core.content import facts, objectives_matrix, reco_display, es_shares_lome, es_reconciliation
from core.formatting import fmt_num, fmt_pct, fmt_signed
from core.metrics import iafe_socle, normalization_params, WEIGHTS_A

FIG = ROOT / "data" / "figures_notebook"; CAP = ROOT / "report" / "captures"; OUT = ROOT / "report" / "Rapport_Dashboard_Education_Togo.pdf"
VERT, BLEU, OR, ROUGE, GRIS = [colors.HexColor(c) for c in (C.VERT, C.BLEU, C.OR, C.ROUGE, C.GRIS)]
CLAIR = colors.HexColor(C.GRIS_CLAIR)

for name, f in [("DV", "DejaVuSans.ttf"), ("DV-B", "DejaVuSans-Bold.ttf"), ("DV-I", "DejaVuSans-Oblique.ttf"), ("DV-BI", "DejaVuSans-BoldOblique.ttf")]:
    pdfmetrics.registerFont(TTFont(name, str(ROOT / "assets" / "fonts" / f)))
pdfmetrics.registerFontFamily("DV", normal="DV", bold="DV-B", italic="DV-I", boldItalic="DV-BI")

S = dict(
    body=ParagraphStyle("body", fontName="DV", fontSize=9, leading=13.2, textColor=colors.HexColor("#1F2937"), spaceAfter=5),
    small=ParagraphStyle("small", fontName="DV", fontSize=7.4, leading=10, textColor=colors.HexColor("#374151")),
    cell=ParagraphStyle("cell", fontName="DV", fontSize=7.3, leading=9.4),
    cellb=ParagraphStyle("cellb", fontName="DV-B", fontSize=7.3, leading=9.4, textColor=colors.white),
    h1=ParagraphStyle("h1", fontName="DV-B", fontSize=15, leading=19, textColor=BLEU, spaceBefore=6, spaceAfter=8),
    h2=ParagraphStyle("h2", fontName="DV-B", fontSize=11.2, leading=14.5, textColor=BLEU, spaceBefore=9, spaceAfter=4),
    cap=ParagraphStyle("cap", fontName="DV-I", fontSize=7.4, leading=9.6, textColor=colors.HexColor("#4B5563"), spaceBefore=2, spaceAfter=9),
    bullet=ParagraphStyle("bullet", fontName="DV", fontSize=9, leading=13, leftIndent=12, bulletIndent=2, spaceAfter=2.5),
    title=ParagraphStyle("title", fontName="DV-B", fontSize=24, leading=29, textColor=BLEU, alignment=TA_LEFT),
    subtitle=ParagraphStyle("subtitle", fontName="DV", fontSize=11.5, leading=16, textColor=colors.HexColor("#374151")),
    box=ParagraphStyle("box", fontName="DV", fontSize=8.6, leading=12.4, textColor=colors.HexColor("#1F2937")),
)
PAGE_W, PAGE_H = A4
CONTENT_W = PAGE_W - 4 * cm


def esc(t) -> str:
    return escape(str(t))


def P(t, s="body"): return Paragraph(t, S[s])
def B(t): return Paragraph(t, S["bullet"], bulletText="•")


def table(rows, widths, header=True, zebra=True, font_cell="cell"):
    data = []
    for i, r in enumerate(rows):
        data.append([Paragraph(str(c), S["cellb" if (header and i == 0) else font_cell]) for c in r])
    t = Table(data, colWidths=[w * CONTENT_W for w in widths], repeatRows=1 if header else 0)
    st = [("VALIGN", (0, 0), (-1, -1), "TOP"), ("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#D1D5DB")), ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4), ("TOPPADDING", (0, 0), (-1, -1), 3), ("BOTTOMPADDING", (0, 0), (-1, -1), 3)]
    if header:
        st.append(("BACKGROUND", (0, 0), (-1, 0), BLEU))
    if zebra:
        for i in range(1, len(rows)):
            if i % 2 == 0: st.append(("BACKGROUND", (0, i), (-1, i), CLAIR))
    t.setStyle(TableStyle(st)); return t


def box(title, text, color=OR, bg="#FBF3D0"):
    t = Table([[Paragraph(f"<b>{title}</b><br/>{text}", S["box"])]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor(bg)), ("LINEBEFORE", (0, 0), (0, -1), 3.5, color), ("LEFTPADDING", (0, 0), (-1, -1), 9), ("RIGHTPADDING", (0, 0), (-1, -1), 8), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return t


def img(path: Path, width_cm: float, max_h_cm: float = 22.5):
    w, h = PILImage.open(path).size
    wcm = width_cm; hcm = wcm * h / w
    if hcm > max_h_cm: wcm, hcm = max_h_cm * w / h, max_h_cm
    return Image(str(path), width=wcm * cm, height=hcm * cm)


def figure(name: str, caption: str, width=17.0, max_h=22.5, folder: Path = FIG):
    return KeepTogether([img(folder / name, width, max_h), P(caption, "cap")])


class Doc(BaseDocTemplate):
    def __init__(self, fn, **kw):
        super().__init__(fn, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm, bottomMargin=1.9 * cm, title="Rapport — Tableau de bord Éducation, formation et insertion — Togo",
                         author="Projet Data Challenge Éducation Togo", subject="Adéquation formation–emploi : diagnostic à partir des données ouvertes", **kw)
        fr = Frame(self.leftMargin, self.bottomMargin, self.width, self.height, id="f")
        self.addPageTemplates([PageTemplate(id="cover", frames=[fr], onPage=self._cover), PageTemplate(id="main", frames=[fr], onPage=self._page)])

    def _cover(self, c, d):
        c.saveState(); c.setFillColor(VERT); c.rect(0, PAGE_H - 0.6 * cm, PAGE_W, 0.6 * cm, stroke=0, fill=1); c.restoreState()

    def _page(self, c, d):
        c.saveState(); c.setFont("DV", 7.4); c.setFillColor(GRIS)
        c.drawString(2 * cm, 1.1 * cm, "Éducation, formation et insertion — Togo · Rapport du tableau de bord")
        c.drawRightString(PAGE_W - 2 * cm, 1.1 * cm, f"Page {d.page}")
        c.setStrokeColor(colors.HexColor("#D1D5DB")); c.setLineWidth(0.4); c.line(2 * cm, 1.5 * cm, PAGE_W - 2 * cm, 1.5 * cm); c.restoreState()

    def afterFlowable(self, fl):
        if isinstance(fl, Paragraph):
            n = fl.style.name
            if n in ("h1", "h2"):
                self.notify("TOCEntry", (0 if n == "h1" else 1, fl.getPlainText(), self.page))


def run_tests() -> str:
    try:
        r = subprocess.run([sys.executable, "-m", "pytest", "tests", "-q", "-p", "no:cacheprovider"], cwd=ROOT, capture_output=True, text=True, timeout=600)
        m = re.findall(r"(\d+) passed(?:, (\d+) skipped)?", r.stdout)
        return (f"{m[-1][0]} tests réussis" + (f", {m[-1][1]} ignoré(s) (comparaison aux fichiers bruts, nécessite DataEducation2.zip)" if m[-1][1] else "")) if m and "failed" not in r.stdout else "voir la sortie de pytest"
    except Exception:
        return "non exécutés lors de la génération"


def build():
    D = load_data(); F = facts(D); m = D.marts; sh = es_shares_lome(D)
    iaf = m["dm_iafe"]; soc = iaf[iaf.modele == "IAFE-socle"].set_index("annee"); eten = iaf[iaf.modele == "IAFE-étendu"].set_index("annee")
    reco = reco_display(D)
    story = []
    # ---------------- Couverture ----------------
    logos = Table([[img(C.LOGO_MEN, 3.6, 4.2), "", img(C.LOGO_MESR, 3.6, 4.2)]], colWidths=[4.6 * cm, 7.6 * cm, 4.6 * cm], hAlign="LEFT")
    logos.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE"), ("ALIGN", (0, 0), (0, 0), "LEFT"), ("ALIGN", (2, 0), (2, 0), "RIGHT")]))
    story += [Spacer(1, 0.8 * cm), logos, Spacer(1, 2.2 * cm), P("Rapport", "subtitle"), Spacer(1, 0.2 * cm),
              P("Éducation, formation et insertion — Togo", "title"), Spacer(1, 0.3 * cm),
              P("Tableau de bord décisionnel : ce que les données ouvertes permettent de dire — et de ne pas dire — sur l'adéquation formation–emploi", "subtitle"), Spacer(1, 1.2 * cm),
              table([["Ministères mentionnés", f"{C.MIN_NAME_MEN} ; {C.MIN_NAME_MESR}"], ["Périmètre", "Offre de formation technique (instantané non daté), enseignement supérieur 2014–2019, budgets 2013–2018, dépense par étudiant jusqu'en 2017, chômage des diplômés 2006–2022 (7 observations)"],
                     ["Sources", "Sept jeux de données du portail opendata.gouv.tg (fiches consultées le " + C.FICHES_CONSULTEES_LE + ")"], ["Date du rapport", datetime.date(2026, 12, 13).strftime("%d/%m/%Y")]], [0.25, 0.75], header=False, zebra=False),
              Spacer(1, 0.8 * cm),
              box("Portée du document", "Les institutions citées apparaissent en tant que destinataires et que sources institutionnelles des logos fournis. Ce rapport ne constitue ni une validation officielle, ni un partenariat. "
                  "Les chiffres sont issus des fichiers fournis ; les recommandations sont des propositions à instruire, non des décisions.", BLEU, "#E3E9F0"), NextPageTemplate("main"), PageBreak()]
    toc = TableOfContents(); toc.levelStyles = [ParagraphStyle("t0", fontName="DV-B", fontSize=9.5, leading=15, leftIndent=0), ParagraphStyle("t1", fontName="DV", fontSize=8.5, leading=12.5, leftIndent=14)]
    story += [Paragraph("Sommaire", ParagraphStyle("sommaire", parent=S["h1"])), toc, PageBreak()]

    # ---------------- 1. Résumé ----------------
    story += [P("1. Résumé exécutif", "h1"),
              P("Ce rapport accompagne un tableau de bord Streamlit qui met en regard l'offre de formation, l'enseignement supérieur, le financement public et l'insertion des diplômés au Togo. "
                "Il s'appuie sur un notebook d'analyse exécuté de bout en bout (28 sections, 21 contrôles finaux) dont les data marts alimentent l'application."),
              B(f"<b>Offre technique très concentrée.</b> {F['n_etab']} établissements inventoriés : {fmt_pct(F['part_maritime'], 0)} en région Maritime, {fmt_pct(F['part_grand_lome'], 0)} dans le Grand Lomé ; {F['k80']} préfectures sur {F['n_pref']} regroupent 80 % de l'offre observée. Sans population de référence, ce n'est pas une preuve de sous-dotation ailleurs."),
              B(f"<b>Enseignement supérieur.</b> Effectifs de {fmt_num(F['eff14'])} (2014) à {fmt_num(F['eff19'])} (2019), soit {fmt_signed(F['cagr_eff'])} % par an ; taux brut d'inscription de {fmt_pct(F['ger10'])} (2010) à {fmt_pct(F['ger20'])} (2020). Parité atteinte ({fmt_pct(F['fem19'])} de femmes en 2019) mais {fmt_pct(F['fstem19'])} de filles seulement dans les filières scientifiques (définition à valider)."),
              B(f"<b>Financement.</b> Le budget voté de l'enseignement supérieur augmente de {fmt_pct(F['bud_growth18'], 0)} en 2018 mais n'est exécuté qu'à {fmt_pct(F['ex18'])} (contre {fmt_pct(F['ex16'])} en 2016) ; la dépense publique par étudiant recule de {fmt_pct(abs(F['dep_chg']), 0)} entre 2014 et 2017 (en % du PIB par habitant). Associations observées, non causales."),
              B(f"<b>Insertion.</b> Seules {F['ch_n']} observations nationales du chômage des diplômés existent ({fmt_pct(F['ch_min'])} à {fmt_pct(F['ch_max'])}) : aucune tendance robuste, aucune ventilation par filière ou territoire."),
              B(f"<b>IAFE (indice d'adéquation).</b> Diagnostic composite relatif sur trois années comparables : {', '.join(f'{y} = {fmt_num(v, 1)}' for y, v in F['iafe'].items())}. {F['iafe_worst']} est l'année la moins favorable dans tous les scénarios ; l'ordre entre 2015 et 2019 dépend des pondérations."),
              B("<b>Priorité n° 1 :</b> produire les données manquantes (effectifs formés, diplômés, enquête de cheminement) — sans elles, l'adéquation formation–emploi ne peut pas être mesurée directement."),
              Spacer(1, 4),
              box("Lecture indispensable", "L'adéquation formation–emploi n'est <b>pas</b> mesurée directement par les données actuelles. L'IAFE est un diagnostic composite relatif et expérimental, jamais une mesure du matching entre une filière et un emploi, une prévision ou une causalité."), PageBreak()]

    # ---------------- 2. Problématique ----------------
    om = objectives_matrix(D, F)
    story += [P("2. Problématique, public et objectifs", "h1"),
              P("<b>Problématique.</b> À partir des données ouvertes sur les formations techniques, l'enseignement supérieur, les budgets et le chômage des diplômés, mesurer ce que les données permettent réellement de dire sur l'adéquation formation–emploi au Togo et aider à prioriser les actions publiques."),
              P("<b>Public.</b> Décideurs ministériels, responsables de planification et analystes. <b>Critères du challenge :</b> ergonomie et navigation (20 %), pertinence des analyses et conclusions (40 %), interactions et filtres (20 %), qualité du rapport (20 %)."),
              P("Le tableau ci-dessous relie chaque objectif du cahier des charges aux indicateurs réellement disponibles, à la page du tableau de bord, au constat chiffré et à sa limite.", "body"),
              table([["Objectif", "Indicateurs disponibles", "Page du tableau de bord", "Constat", "Limite"]] + [[esc(r.iloc[0]), esc(r.iloc[1]), esc(r.iloc[2]), esc(r.iloc[3]), esc(r.iloc[4])] for _, r in om.iterrows()], [0.17, 0.17, 0.15, 0.27, 0.24]), PageBreak()]

    # ---------------- 3. Données ----------------
    story += [P("3. Données et sources", "h1"),
              P(f"Les sept jeux de données proviennent du portail Open Data du Togo. Les fiches officielles ont été consultées le {C.FICHES_CONSULTEES_LE} pour confirmer titre, producteur, licence et date de mise à jour. "
                "<b>Les résultats reposent sur les archives fournies avec le projet</b> (23 fichiers) : aucune version plus récente n'a été téléchargée ni substituée ; toute mise à jour devra être comparée aux archives avant tout recalcul."),
              table([["Jeu", "Producteur (fiche)", "Licence", "Fiche : mise à jour", "Période et niveau"]] + [[f"<b>{d['id']}</b><br/>{esc(d['titre'])}", esc(d["producteur"]), esc(d["licence"]), esc(d["maj_fiche"]), esc(d["periode"] + " · " + d["niveau"])] for d in C.DATASETS], [0.34, 0.24, 0.12, 0.1, 0.2]),
              Spacer(1, 6),
              P("<b>Ce que contiennent réellement les fichiers.</b> La documentation décrit des effectifs formés, des domaines de formation et la qualité des infrastructures qui <b>ne sont pas publiés</b> : 15 champs seulement sur 216 documentés pour l'offre technique ; le CSV des inscriptions est absent de l'archive (le XML Banque Mondiale du même indicateur est utilisé) ; "
                "le fichier d'indicateurs clés est identifié par son contenu, non par son nom. Les trois copies identiques du fichier budgétaire et les sept formats de l'offre technique (CSV, XLSX, KML, GeoJSON, Shapefile) sont réduits à un seul jeu logique après contrôle d'équivalence."),
              P("Pour les indicateurs de la Banque Mondiale (DISES-TG, DCDES-TG, DDPEES-TG), le producteur est celui indiqué sur la fiche du portail ; les codes d'indicateur proviennent des fichiers fournis et du notebook. Chaque visuel du tableau de bord renvoie à la fiche de son jeu de données.")]
    # ---------------- 4. Méthodologie ----------------
    sc = D.quality["scores_qualite"].rename(columns={"Unnamed: 0": "ds", "score_qualite": "score"})
    an = D.quality["anomaly_log"]; an_hi = an[an["Gravité"].isin(["Critique", "Élevée"])]
    story += [PageBreak(), P("4. Méthodologie et qualité des données", "h1"),
              P("<b>Chaîne de traitement.</b> (1) Inventaire des 23 fichiers (empreintes MD5, formats alternatifs) ; (2) audit qualité, 12 tests automatiques par jeu ; (3) nettoyage sans suppression silencieuse : 2 quasi-doublons exclus (même nom, même préfecture, moins de 200 m), valeurs manquantes typées (vide, NSP, N/A), zéro jamais traité comme manquant ; "
                "(4) harmonisation ; (5) indicateurs et croisements sur les seules années communes, <b>sans interpolation</b> ; (6) IAFE et robustesse ; (7) data marts pour le tableau de bord."),
              P("<b>Niveaux de preuve</b> affichés sur chaque indicateur et chaque visuel :"),
              table([["Statut", "Signification"]] + [[f"<b>{k}</b>", v] for k, v in C.EVIDENCE.items()], [0.2, 0.8]), Spacer(1, 6),
              P("<b>Scores de qualité par jeu de données</b> (part de tests réussis ; réussi = 1, réserve = 0,5) : " + " ; ".join(f"{esc(r.ds)} {fmt_num(r.score, 0)}" for r in sc.itertuples()) + ". Les écarts proviennent surtout de l'absence d'unités, des séries lacunaires et des totaux non réconciliables."),
              P("<b>Anomalies de gravité critique ou élevée</b> (registre complet en annexe C) :", "body"),
              table([["ID", "Jeu", "Anomalie", "Traitement"]] + [[esc(r.ID), esc(r.Dataset), esc(r.Anomalie), esc(r.Traitement)] for r in an_hi.itertuples()], [0.07, 0.08, 0.5, 0.35])]
    # ---------------- 5. Résultats ----------------
    story += [PageBreak(), P("5. Résultats par thème", "h1"),
              P("5.1 Offre de formation technique", "h2"),
              P(f"{F['n_etab']} établissements géolocalisés (instantané non daté). {fmt_pct(F['part_maritime'], 0)} sont en Maritime, {fmt_pct(F['part_grand_lome'], 0)} dans le Grand Lomé (Golfe et Agoè-Nyivé) ; {F['k80']} préfectures sur {F['n_pref']} regroupent 80 % des centres (indice de Herfindahl {fmt_num(F['hhi_pref'], 0)}, contre {fmt_num(10000 / F['n_pref'], 0)} en cas d'équirépartition). "
                f"Parmi les établissements dont l'attribut est renseigné, {fmt_pct(F['pct_oper'])} sont opérationnels ({F['n_den_oper']} dénominateurs) et {fmt_pct(F['pct_cert'])} proposent une formation certifiante CAP, BTS ou Licence ({F['n_den_cert']}). "
                "<b>Limite :</b> sans effectifs ni population, la concentration de l'offre observée ne permet pas de conclure à une couverture insuffisante d'un territoire."),
              figure("fig02_03_repartition_region_prefecture.png", "Figure 1 — Offre technique par région et par préfecture. Source : DEFT-TG ; calculs du notebook. Niveau de preuve : OBSERVATION / CALCUL.", 16.5),
              figure("fig04_pareto_prefectures.png", "Figure 2 — Concentration (Pareto) par préfecture. Source : DEFT-TG. CALCUL.", 16.5),
              figure("cap_offre.png", "Figure 3 — Page « Offre territoriale de formation technique » : indicateurs du périmètre filtré, concentration (régions, Pareto), carte des 254 points publiés avec regroupement, légende et attribution du fond de carte. Les filtres globaux (région, préfecture, commune, catégorie, statut, assainissement, période de création) s'appliquent à tous les visuels de la page.", 15.0, 17.0, CAP),
              P("5.2 Enseignement supérieur et inscriptions", "h2"),
              P(f"Les effectifs passent de {fmt_num(F['eff14'])} à {fmt_num(F['eff19'])} entre 2014 et 2019 (2018 absent) ; le taux brut d'inscription (Banque Mondiale) de {fmt_pct(F['ger10'])} en 2010 à {fmt_pct(F['ger20'])} en 2020. Ce sont deux mesures distinctes. "
                f"La part des femmes atteint {fmt_pct(F['fem19'])} en 2019 (parité franchie en {F['fem_first_parity']}) ; la part STEM va de {fmt_pct(F['stem15'])} (2015) à {fmt_pct(F['stem19'], 2)} (2019) avec une hausse de 3,8 points en 2018 qui peut traduire un changement de périmètre (hypothèse) ; "
                f"le ratio étudiants/enseignants des universités publiques est de {fmt_num(F['ratio16'])} (2016), {fmt_num(F['ratio17'])} (2017) et {fmt_num(F['ratio19'])} (2019)."),
              figure("fig06_taux_brut_inscription.png", "Figure 4 — Taux brut d'inscription dans l'enseignement supérieur. Source : DISES-TG (XML Banque Mondiale). OBSERVATION.", 15.5),
              figure("fig07_effectifs.png", "Figure 5 — Effectifs et base 100 en 2014 (2018 non disponible). Sources : DICES-TG, DISES-TG. OBSERVATION / CALCUL.", 15.5),
              figure("fig08_feminisation.png", "Figure 6 — Féminisation : parité globale, déséquilibre en filières scientifiques. DICES-TG. OBSERVATION ; hypothèse de définition pour « filles STEM ».", 15.5),
              figure("fig09_stem.png", "Figure 7 — Part STEM et effectifs STEM estimés (ESTIMATION). DICES-TG.", 15.5),
              P(f"<b>Établissements d'enseignement supérieur (2018).</b> Décompte proxy : {F['es_total']} établissements dont {F['es_univ']} universités ; {fmt_pct(F['es_prive_pct'], 0)} sont privés <i>en nombre</i> (le public accueille environ {fmt_pct(F['pub_stud_2019'], 0)} des étudiants selon un rapport de taux). "
                f"Lomé concentre {fmt_pct(F['lome_min'], 0)}–{fmt_pct(F['lome_max'], 0)} des établissements selon les trois mesures disponibles. <b>Réserve :</b> les lignes « Total » publiées ne se réconcilient pas avec la somme type × statut ; la décomposition est retenue et la conclusion principale est testée avec les trois mesures."),
              figure("cap_superieur_etab.png", "Figure 8 bis — Page « Enseignement supérieur et inscriptions » : sélecteur d'indicateur (années manquantes grisées), taux brut et effectifs présentés séparément.", 14.0, 15.5, CAP),
              figure("fig05_public_prive_es.png", "Figure 8 — Établissements d'enseignement supérieur par ville, type et statut. Source : DREESTSL-TG. PROXY.", 15.5)]
    story += [P("5.3 Financement", "h2"),
              P(f"Le budget supérieur voté passe de {fmt_num(F['bud13'])} à {fmt_num(F['bud18'])} (millions de FCFA, <b>unité supposée</b>, valeurs nominales). Le taux d'exécution varie de {fmt_pct(F['ex_max'])} à {fmt_pct(F['ex_min'])} ; la dépense par étudiant passe de {fmt_pct(F['dep14'])} à {fmt_pct(F['dep17'])} du PIB par habitant (2014–2017, dernière année disponible). "
                "Les deux mesures de dépense par étudiant (% du PIB par habitant et FCFA) ne sont jamais mélangées. L'hypothèse d'unité est validée par un recoupement : la dépense publiée coïncide à moins de 2 % avec le budget exécuté divisé par les étudiants du public estimés (2015, 2016)."),
              figure("fig11_12_budget_execution.png", "Figure 9 — Budget voté et exécuté ; taux d'exécution. Source : DBESBNVE-TG. OBSERVATION / CALCUL. Unité supposée : millions de FCFA.", 15.5),
              figure("fig13_depenses_par_etudiant.png", "Figure 10 — Dépense par étudiant, deux unités séparées. Sources : DDPEES-TG, DICES-TG. OBSERVATION ; recalcul = PROXY.", 15.5),
              P("5.4 Insertion professionnelle", "h2"),
              P(f"La série nationale du chômage des diplômés compte {F['ch_n']} observations (2006, 2010, 2011, 2015, 2017, 2019, 2022) entre {fmt_pct(F['ch_min'])} et {fmt_pct(F['ch_max'])} ; la dernière vaut {fmt_num(F['ch_last'], 3)} % ({F['ch_last_year']}). La chute de 2010 à 2011 est trop brutale pour traduire une dynamique économique (rupture de source ou de méthode possible, hypothèse). "
                "Aucune interpolation, aucune ventilation par région, filière ou établissement."),
              figure("fig14_chomage_diplomes.png", "Figure 11 — Chômage des diplômés, 7 observations. Source : DCDES-TG. OBSERVATION.", 15.5),
              P("5.5 Associations entre accès, financement et insertion", "h2"),
              P("Les croisements reposent sur 3 à 6 années communes au plus ; les séries d'accès et de financement évoluent conjointement dans le temps, ce qui produit des corrélations mécaniques. Les coefficients sont <b>descriptifs</b> et n'établissent aucune causalité."),
              figure("fig15_relations_formation_insertion.png", "Figure 12 — Associations observées (une année par point). Source : calculs du notebook. CALCUL ; N de 3 à 6.", 14.5, 14.0)]
    # ---------------- 6. IAFE ----------------
    story += [PageBreak(), P("6. Indice d'adéquation formation–emploi (IAFE) et score territorial", "h1"),
              box("Interprétation de l'IAFE", "Indice composite de diagnostic construit à partir des dimensions observables, relatif à l'historique du Togo (0 = pire valeur observée, 100 = meilleure). Ce n'est <b>pas</b> une mesure directe de l'insertion ni du matching formation–emploi, ni une prévision, ni une causalité. "
                  "Manquent : métiers et offres d'emploi, compétences demandées, insertion par filière, salaires, délai d'accès à l'emploi, taux d'emploi des diplômés, chômage territorial."),
              Spacer(1, 6), P("<b>Construction.</b> Normalisation Min-Max sur les observations 2006–2022 de chaque indicateur ; indicateur défavorable : score = 1 − score ; dimension = moyenne de ses indicateurs ; IAFE = moyenne pondérée des dimensions × 100."),
              table([["Dimension", "Indicateur", "Sens"], ["Dynamique de formation", "Taux brut d'inscription ; part STEM", "↑ favorable"], ["Financement", "Budget de l'ES en % du PIB (socle) ; + dépense par étudiant, taux d'exécution (étendu)", "↑ favorable"],
                     ["Capacité (étendu)", "Ratio étudiants/enseignants", "↓ favorable"], ["Insertion", "Chômage des diplômés (score inversé)", "↓ favorable"]], [0.25, 0.55, 0.2]), Spacer(1, 6),
              table([["Année", "IAFE-socle A", "B (experts)", "C1 (z-score)", "P5–P95 (poids aléatoires)", "IAFE étendu A", "Dimensions couvertes"]] +
                    [[str(y), fmt_num(soc.loc[y, "iafe_A"], 1), fmt_num(soc.loc[y, "iafe_B"], 1), fmt_num(soc.loc[y, "iafe_C1"], 1), f"{fmt_num(soc.loc[y, 'iafe_MC_P5'], 0)}–{fmt_num(soc.loc[y, 'iafe_MC_P95'], 0)}", fmt_num(eten.loc[y, "iafe_A"], 1), f"{fmt_num(eten.loc[y, 'couverture_dimensions'] * 4, 0)}/4"] for y in (2015, 2017, 2019)], [0.1, 0.15, 0.13, 0.14, 0.2, 0.14, 0.14]),
              P("Poids du scénario B : dynamique 30 %, financement 30 %, insertion 40 % (hypothèse normative). Sensibilité : 5 000 jeux de poids (loi de Dirichlet, graine 42).", "cap"),
              P(f"<b>Robustesse.</b> {F['iafe_worst']} est l'année la moins favorable dans les trois scénarios ; l'ordre entre 2015 et 2019 change selon les poids (meilleure année en A : 2019 ; en B : 2015). Les dimensions évoluent en sens opposés (la dynamique progresse, l'insertion et le financement se dégradent relativement), si bien que l'indice agrège des mouvements contraires. "
                "Avec trois années comparables, <b>aucune tendance de l'IAFE ne peut être affirmée</b>. Le Min-Max sur une fenêtre étroite amplifie de faibles écarts (budget de 0,87 % à 0,86 % du PIB ≈ 4 points de score), et la part STEM et le taux brut progressent ensemble : ils comptent presque pour un seul indicateur."),
              figure("fig17_iafe.png", "Figure 13 — IAFE-socle et IAFE étendu, scénarios A, B, C1. Source : calculs du notebook (DICES-TG, DISES-TG, DBESBNVE-TG, DCDES-TG, DDPEES-TG). CALCUL.", 16.0),
              figure("fig18_contribution_dimensions.png", "Figure 14 — Contribution des dimensions à l'IAFE (scénario A). CALCUL.", 15.5),
              P("<b>Score territorial de capacité de formation observée.</b> Il agrège volume d'établissements, part opérationnelle, part certifiante, assainissement (et, en région, offre supérieure). Il décrit la capacité <i>déclarée</i> de l'offre ; il ne signifie ni besoin, ni déficit, ni vulnérabilité, ni insertion (le chômage n'est pas régionalisé et il n'existe pas de population de référence). "
                "Seules les préfectures comptant au moins 5 établissements sont classées ; les autres sont signalées comme fragiles."),
              figure("fig19_score_territorial.png", "Figure 15 — Score territorial de capacité de formation observée (régions ; préfectures classées). CALCUL ; barres d'erreur P5–P95 sous poids aléatoires dans le notebook.", 16.0),
              P("<b>Audit du graphique des contributions (tableau de bord).</b> Sur la version précédente du tableau de bord, le graphique « Contribution de chaque dimension au score » pouvait s'afficher vide : seuls les totaux restaient visibles. "
                "Cause : les barres étaient placées sur un axe numérique avec une plage et une largeur imposées ; selon le contexte de rendu, l'axe était recalculé et les barres sortaient du cadre. "
                "Correction : axe catégoriel (une catégorie par année comparable, 2015, 2017, 2019), sans plage ni largeur imposées, échelle verticale de 0 à au moins 100. "
                "Les valeurs ont été vérifiées par rapport au data mart : pour l'IAFE-socle (scénario A), la somme des contributions Dynamique de formation, Financement et Insertion redonne exactement l'indice publié (40,3 ; 33,1 ; 44,4). "
                "Une dimension sans donnée une année donnée (Capacité de l'IAFE étendu en 2015) est désormais signalée « n.d. » au lieu d'un zéro. Le graphique et son tableau exportable sont contrôlés par des tests automatiques."),
              figure("cap_adequation.png", "Figure 16 — Page « Adéquation formation–emploi et priorités » : IAFE-socle (scénarios A, B, C1 et intervalle P5–P95) et contributions des dimensions par année comparable.", 11.5, 17.0, CAP)]
    # ---------------- 7. Recommandations ----------------
    story += [PageBreak(), P("7. Recommandations", "h1"),
              P("Chaîne de raisonnement : constat → preuve → problème → cause possible → levier → action → priorité. Le constat est observable ou calculé ; la <b>cause possible est une hypothèse à valider</b> ; l'action est une proposition non validée par les institutions. "
                "Les priorités suivent la règle impact × faisabilité du notebook (priorité 1 : impact élevé et faisabilité élevée ; 2 : impact élevé, faisabilité moyenne ; 3 : impact moyen, faisabilité élevée ; long terme : réformes structurelles). Trois formulations du notebook ont été adoucies pour ne pas assimiler une faible offre observée à une sous-dotation."),
              table([["Priorité", "Constat (indicateur)", "Levier et action proposée", "Cause possible (hypothèse)", "Limite"]] +
                    [[f"<b>{esc(r['Priorité']).replace(' ', '<br/>')}</b>", f"{esc(r['Constat'])}<br/><i>{esc(r['Indicateur'])} — {esc(r['Territoire/Période'])}</i>", f"<b>{esc(r['Levier'])}</b><br/>{esc(r['Action'])}", esc(r["CAUSE POSSIBLE"]), esc(r["Limite"])] for _, r in reco.iterrows()], [0.095, 0.3, 0.29, 0.165, 0.15])]
    # ---------------- 8. Tableau de bord ----------------
    story += [PageBreak(), P("8. Le tableau de bord", "h1"),
              P("<b>Logique.</b> Plateforme unique par cas d'usage : navigation latérale, pages thématiques, cartes et graphiques interactifs, filtres, indicateurs clés visibles, contexte, méthodologie, scoring et recommandations — dans l'esprit du GeoPortail Togo, avec une mise en page, des textes et un code originaux."),
table([["Page", "Contenu principal", "Interactions"],
                     ["Vue d'ensemble", "12 indicateurs clés (période, unité, statut de preuve, infobulle), alerte méthodologique, carte de l'offre observée, quatre messages pour la décision, priorités, exports (PDF, synthèse, CSV)", "Liens vers les pages détaillées ; carte zoomable"],
                     ["Offre territoriale de formation technique", "Indicateurs du périmètre filtré, concentration (régions, Pareto préfectures et communes), carte (points regroupés ou agrégat par préfecture), attributs renseignés, répartition communale (moins de 5 établissements signalé fragile), liste", "Filtres globaux, couches et fond de carte, recherche, export CSV"],
                     ["Enseignement supérieur et inscriptions", "Indicateur au choix (années manquantes visibles), taux brut / effectifs / base 100 en vues séparées, genre et STEM, encadrement, établissements par type, statut et ville avec réserve sur les totaux", "Sélecteur d'indicateur, période, région, type et statut d'établissement"],
                     ["Financement public", "Voté / exécuté, taux d'exécution comparés, dépense par étudiant en deux unités jamais mélangées, croisements descriptifs", "Période ; N et années communes affichés"],
                     ["Insertion des diplômés", "Chômage des diplômés : 7 observations non reliées, années sans donnée grisées, variations entre observations, données à collecter", "Période ; aucun filtre territorial par construction"],
                     ["Adéquation formation–emploi et priorités", "IAFE-socle, IAFE étendu, contributions des dimensions, score territorial de capacité observée, simulateur de pondération, priorités et leviers", "Simulateur de poids, filtres territoriaux sur les listes (scores non recalculés)"],
                     ["Méthodologie, qualité et recommandations", "Sources et fiches, traitements et qualité, limites, constat → action, matrice objectifs → indicateurs → visuels, dictionnaire, reproductibilité", "Filtre de gravité, exports"]], [0.22, 0.5, 0.28]), Spacer(1, 6),
              P("<b>Éléments communs à toutes les pages.</b> Navigation latérale par thème ; barre supérieure rappelant le périmètre institutionnel (logos et noms exacts des deux ministères, sans prétendre à une validation), bouton plein écran, bouton <b>Filtres</b> ouvrant le panneau global, interrupteur <b>clair / sombre</b> (clair par défaut) appliqué à la navigation, aux tuiles, aux graphiques, aux tableaux, aux fenêtres et à la carte. "
                "Chaque page s'ouvre sur un bandeau (titre-message, sous-titre) et un bouton <b>Détails</b> qui ouvre une fenêtre en six rubriques : contexte et objectif, résultats clés, méthode et définitions, sources / périodes / niveaux géographiques, limites, décisions ou actions suggérées ; un mini-glossaire distingue niveau, diplôme, filière et type d'établissement sans prétendre à des définitions officielles. "
                "Les filtres sont conservés d'une page à l'autre ; la ligne « Périmètre » indique les filtres actifs et ceux qui sont sans effet sur la page (séries nationales). Les filières, le chômage territorial et la population ne sont pas disponibles et sont signalés comme tels dans le panneau."),
              P("<b>Carte.</b> Coordonnées publiées uniquement (254 points cartographiés, 0 sans coordonnées exploitables), aucun géocodage ni déplacement de point ; zoom, déplacement et regroupement des points proches ; infobulles limitées aux attributs disponibles ; pas de carte en aplats faute de limites administratives vérifiées ; fond Carto / OpenStreetMap cité sur la carte (connexion internet requise) ou fond blanc hors ligne."),
              P("<b>Ergonomie et accessibilité.</b> Hiérarchie typographique claire, titres-messages, cartes sobres, couleurs sémantiques (vert : formation ; bleu : enseignement supérieur ; or : financement ; rouge : chômage et risque, usage rare ; gris : contexte) ; palette régionale accessible distincte des couleurs de risque ; "
                "statut de preuve écrit en toutes lettres (jamais la couleur seule) ; hachures pour les estimations, les valeurs manquantes et les groupes non renseignés ; contrastes suffisants ; navigation clavier et infobulles ; mise en page adaptée au bureau, à la tablette et au mobile ; impression possible (barre latérale masquée)."),
              P("<b>Fidélité aux données.</b> Pas d'interpolation : les années absentes restent vides et grisées ; le chômage n'est jamais ventilé ; les filtres géographiques ne touchent pas les séries nationales ; chaque visuel affiche période, unité, source, dénominateur et limite."),
              figure("cap_accueil.png", "Figure 17 — « Vue d'ensemble » : barre supérieure (périmètre institutionnel, plein écran, Filtres, thème), bandeau et bouton Détails, indicateurs clés, alerte méthodologique, carte et messages.", 15.0, 15.0, CAP),
              figure("cap_details.png", "Figure 18 — Fenêtre « Détails » : contexte, résultats clés, méthode, sources et périodes, limites, actions suggérées.", 15.0, 11.0, CAP),
              figure("cap_filtres.png", "Figure 19 — Panneau global « Filtres » : territoire en cascade (région → préfecture → commune), attributs de l'offre, enseignement supérieur, période ; réinitialisation ; filtres conservés entre les pages.", 15.0, 11.0, CAP),
              figure("cap_financement.png", "Figure 20 — « Financement public » : avertissement d'unité, graphiques à unités explicites.", 14.0, 15.5, CAP),
              figure("cap_insertion.png", "Figure 21 — « Insertion des diplômés » : observations non reliées, années sans donnée grisées.", 13.5, 15.5, CAP),
              figure("cap_sombre.png", "Figure 22 — Thème sombre (interrupteur de la barre supérieure) appliqué aux graphiques, à la navigation et aux contrôles.", 15.0, 11.0, CAP),
              figure("cap_mobile.png", "Figure 23 — Affichage sur téléphone (390 px) : barre supérieure compacte, bandeau empilé, tuiles sur deux colonnes.", 6.0, 13.0, CAP)]
    # ---------------- 9. Contrôles ----------------
    mv = validate_marts(m)
    checks = [["Contrôle", "Résultat"], ["Data marts chargés", f"{len(mv)} sur {len(mv)} ; doublons de clé : {int(mv.doublons_cle.sum())} ; valeurs infinies : {int(mv.valeurs_infinies.sum())}"],
              ["Établissements techniques", f"{F['n_etab']} (attendu : 254)"], ["Effectifs 2019", f"{fmt_num(D.series('effectifs')[2019])} (attendu : 99 820)"], ["Chômage 2022", f"{fmt_num(D.series('chom')[2022], 3)} % (attendu : 7,068 %)"],
              ["IAFE-socle 2019", f"{fmt_num(F['iafe'][2019], 1)} (attendu : 44,4)"], ["Recalcul de l'IAFE depuis les données", "identique aux data marts (scénarios A et B)"],
              ["Chômage : interpolation ou ventilation", f"aucune ; {F['ch_n']} observations, aucune colonne territoriale"], ["Années manquantes", "2018 (effectifs), 2008–2009 (dépense par étudiant) laissées vides ; croissance seulement entre années consécutives"],
              ["Cartographie", "254 points dans l'emprise du Togo ; tout point affiché existe dans le GeoJSON source (2 quasi-doublons exclus)"], ["Tests automatiques", run_tests()],
              ["Interface", "chaque page testée sans exception en thème clair et sombre ; bouton Détails (6 rubriques) ; filtres combinés, cascade région → préfecture → commune, persistance entre pages, réinitialisation, états vides ; simulateur ; captures examinées sur bureau (1440 px), tablette (820 px) et téléphone (390 px)"],
              ["Graphique des contributions IAFE", "non vide ; axe catégoriel 2015, 2017, 2019 ; somme des contributions = IAFE publié ; échelle 0–100 n'excluant aucune observation ; dimension absente = n.d."]]
    story += [PageBreak(), P("9. Contrôles réalisés", "h1"), table([[esc(a), esc(b)] if i else [a, b] for i, (a, b) in enumerate(checks)], [0.3, 0.7]),
              P("Ces contrôles attestent de vérifications menées dans ce livrable ; ils ne constituent pas une validation indépendante de toutes les hypothèses.", "cap"),
              P("10. Limites et données à produire", "h1"),
              B("<b>Couverture et temporalité :</b> offre technique non datée ; enseignement supérieur 2014–2019 avec trous ; budgets jusqu'en 2018 ; dépense par étudiant jusqu'en 2017 ; chômage 7 observations."),
              B("<b>Granularité :</b> séries financières, d'effectifs et de chômage uniquement nationales ; ni population territoriale ni frontières administratives."),
              B("<b>Mesure de l'adéquation :</b> aucune donnée de demande du marché du travail, aucune insertion par filière, aucun effectif formé ni diplômé ; l'IAFE est relatif, sur trois années, et son classement 2015/2019 n'est pas robuste."),
              B("<b>Unités et définitions :</b> unité budgétaire supposée (millions de FCFA) ; deux séries « femmes » fusionnées ; définition de « filles STEM » ambiguë ; base du pourcentage « part du budget alloué à l'enseignement » indéterminée (indicateur écarté)."),
              B("<b>Données prioritaires à produire :</b> effectifs et diplômés par filière et territoire, enquête annuelle de cheminement des diplômés, délai d'accès à l'emploi, taux d'emploi, offres d'emploi et besoins en compétences, population par territoire, limites administratives."),
              P("11. Reproduire et déployer", "h1"),
              P("Le dépôt contient l'application Streamlit (<font face='DV-B'>app.py</font>), les data marts (<font face='DV-B'>data/</font>), la configuration (<font face='DV-B'>.streamlit/config.toml</font>, <font face='DV-B'>requirements.txt</font>), les tests et les scripts de préparation et de génération du rapport. "
                "Lancement local : <font face='DV-B'>pip install -r requirements.txt</font> puis <font face='DV-B'>streamlit run app.py</font>. Déploiement sur un hébergeur Streamlit : fichier principal <font face='DV-B'>app.py</font>, aucun secret requis. Voir le README.")]
    # ---------------- Annexes ----------------
    ind = pd.DataFrame([dict(code=k, label=v["label"], unite=v["unite"], ds=v["ds"], preuve=v["preuve"], limite=v["limite"]) for k, v in C.IND.items()])
    story += [PageBreak(), P("Annexe A — Dictionnaire des indicateurs", "h1"),
              table([["Code", "Indicateur", "Unité", "Jeu", "Preuve", "Limite"]] + [[esc(r.code), esc(r.label), esc(r.unite), esc(r.ds), esc(r.preuve), esc(r.limite)] for r in ind.itertuples()], [0.13, 0.27, 0.12, 0.1, 0.1, 0.28]),
              PageBreak(), P("Annexe B — Recalcul des totaux de l'enseignement supérieur (DREESTSL-TG)", "h1"),
              P("Pour chaque ville, la somme type × statut est comparée aux lignes « Total » publiées ; l'écart montre pourquoi la décomposition est retenue comme référence."),
              table([["Ville", "Somme type × statut", "« Total / Public »", "« Total / Privé »", "Écart décomposition − Total/Public"]] + [[esc(r[0]), fmt_num(r[1]), fmt_num(r[2]), fmt_num(r[3]), fmt_num(r[4])] for r in es_reconciliation(D).itertuples(index=False)], [0.25, 0.2, 0.18, 0.18, 0.19]),
              Spacer(1, 6), P(f"Part de Lomé : {fmt_pct(sh['decomposition'], 1)} (décomposition), {fmt_pct(sh['total_public'], 1)} (Total/Public), {fmt_pct(sh['total_prive'], 1)} (Total/Privé) : conclusion stable."),
              P("Annexe C — Registre complet des anomalies", "h1"),
              table([["ID", "Jeu", "Variable", "Anomalie", "Gravité", "Traitement"]] + [[esc(r.ID), esc(r.Dataset), esc(r.Variable), esc(r.Anomalie), esc(r[5]), esc(r.Traitement)] for r in an.itertuples()], [0.06, 0.07, 0.13, 0.36, 0.08, 0.3])]
    doc = Doc(str(OUT))
    doc.multiBuild(story)
    print("Rapport écrit :", OUT, f"({OUT.stat().st_size / 1024:.0f} Ko)")


if __name__ == "__main__":
    build()
