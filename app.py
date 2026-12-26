# from __future__ import annotations

# import json

# import pandas as pd
# import plotly.express as px
# import streamlit as st

# from agents.ollama_client import OllamaError, list_models, run_understanding_test
# from core.audit import verify_audit_chain
# from core.benchmark import run_benchmark
# from core.config import APP_VERSION, DB_PATH, DEFAULT_OLLAMA_MODEL, OLLAMA_URL
# from core.db import fetch_all, fetch_one, init_db
# from core.gateway import DataGateway
# from core.privacy import scan_text
# from core.registry import get_agent, get_agents, get_asset_fields
# from core.scenarios import SCENARIOS, run_scenario
# from core.seed import seed_demo_data
# from core.understanding import run_builtin_assessment

# st.set_page_config(
#     page_title="CausalGuard | AI Data Governance",
#     page_icon="🛡️",
#     layout="wide",
#     initial_sidebar_state="expanded",
# )

# init_db()
# seed_demo_data()

# st.markdown(
#     """
# <style>
# @import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

# :root {
#   --bg: #f6f4ef;
#   --surface: #ffffff;
#   --surface-tint: #fbfaf7;
#   --sidebar-bg: #141a17;
#   --sidebar-hover: rgba(255, 255, 255, 0.06);
#   --border: #e3dfd5;
#   --border-strong: #cfc9ba;
#   --ink: #171d1a;
#   --muted: #5d6761;
#   --emerald: #1f5c4d;
#   --emerald-bright: #2c7a67;
#   --emerald-soft: #e6f2ee;
#   --amber: #b46924;
#   --amber-soft: #fdf2e6;
#   --rose: #b83b49;
#   --rose-soft: #fdecef;
#   --radius-lg: 18px;
#   --radius-md: 12px;
#   --shadow-card: 0 10px 30px -14px rgba(23, 29, 26, 0.12), 0 1px 3px rgba(23, 29, 26, 0.04);
# }

# html, body, [class*="css"] {
#   font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
#   color: var(--ink);
# }

# code, pre {
#   font-family: 'JetBrains Mono', monospace;
# }

# [data-testid="stAppViewContainer"] {
#   background:
#     radial-gradient(900px 420px at 85% -8%, rgba(31, 92, 77, 0.08), transparent 65%),
#     radial-gradient(700px 360px at 10% 0%, rgba(180, 105, 36, 0.06), transparent 60%),
#     var(--bg);
# }

# [data-testid="stHeader"] {
#   background: rgba(246, 244, 239, 0.78);
#   backdrop-filter: blur(12px);
# }

# /* Sidebar épurée — aucune zone inférieure et sans cercles radio */
# [data-testid="stSidebar"] {
#   background: linear-gradient(180deg, #141a17 0%, #0e1311 100%);
#   border-right: 1px solid rgba(255, 255, 255, 0.07);
# }
# [data-testid="stSidebar"] [role="radiogroup"] {
#   gap: 5px;
# }
# [data-testid="stSidebar"] [role="radiogroup"] label > div:first-child,
# [data-testid="stSidebar"] [role="radiogroup"] label svg,
# [data-testid="stSidebar"] [role="radiogroup"] [data-baseweb="radio"] > div:first-child,
# [data-testid="stSidebar"] [role="radiogroup"] [data-baseweb="radio"] span:first-child,
# [data-testid="stSidebar"] input[type="radio"] {
#   display: none !important;
#   visibility: hidden !important;
#   width: 0 !important;
#   height: 0 !important;
#   min-width: 0 !important;
#   min-height: 0 !important;
#   margin: 0 !important;
#   padding: 0 !important;
#   opacity: 0 !important;
#   position: absolute !important;
#   pointer-events: none !important;
# }
# [data-testid="stSidebar"] [role="radiogroup"] label {
#   display: flex !important;
#   align-items: center !important;
#   gap: 0 !important;
#   background: transparent;
#   border: 1px solid transparent;
#   border-radius: 11px;
#   padding: 9px 13px;
#   color: #cbd5d0 !important;
#   font-weight: 500;
#   transition: all 0.16s ease;
# }
# [data-testid="stSidebar"] [role="radiogroup"] label:hover {
#   background: var(--sidebar-hover);
#   color: #ffffff !important;
# }
# [data-testid="stSidebar"] [role="radiogroup"] label[data-checked="true"],
# [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
#   background: rgba(44, 122, 103, 0.24);
#   border-color: rgba(110, 207, 179, 0.35);
#   color: #ffffff !important;
#   font-weight: 700;
# }

# /* Boutons de navigation dans la sidebar */
# [data-testid="stSidebar"] .stButton > button {
#   width: 100%;
#   justify-content: flex-start;
#   text-align: left;
#   background: transparent;
#   border: 1px solid transparent;
#   border-radius: 11px;
#   padding: 9px 13px;
#   min-height: 2.55rem;
#   color: #cbd5d0;
#   font-weight: 500;
#   box-shadow: none;
#   transition: all 0.16s ease;
# }
# [data-testid="stSidebar"] .stButton > button:hover {
#   background: var(--sidebar-hover);
#   border-color: rgba(255, 255, 255, 0.08);
#   color: #ffffff;
# }
# [data-testid="stSidebar"] .stButton > button[kind="primary"] {
#   background: rgba(44, 122, 103, 0.24);
#   border: 1px solid rgba(110, 207, 179, 0.35);
#   color: #ffffff;
#   font-weight: 700;
#   box-shadow: none;
# }
# [data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
#   filter: none;
#   background: rgba(44, 122, 103, 0.32);
#   color: #ffffff;
# }

# .block-container {
#   padding-top: 2.1rem;
#   padding-bottom: 3rem;
#   max-width: 1420px;
# }

# /* En-tête éditorial */
# .cg-hero {
#   background: linear-gradient(135deg, #ffffff 0%, #faf8f3 100%);
#   border: 1px solid var(--border);
#   border-radius: var(--radius-lg);
#   padding: 24px 28px;
#   margin-bottom: 1.35rem;
#   box-shadow: var(--shadow-card);
#   position: relative;
#   overflow: hidden;
# }
# .cg-hero::after {
#   content: "";
#   position: absolute;
#   inset: 0 0 auto 0;
#   height: 3px;
#   background: linear-gradient(90deg, var(--emerald), #58a690, var(--amber));
# }
# .cg-kicker {
#   display: inline-flex;
#   align-items: center;
#   gap: 7px;
#   font-size: 0.7rem;
#   font-weight: 800;
#   letter-spacing: 0.13em;
#   text-transform: uppercase;
#   color: var(--emerald);
#   background: var(--emerald-soft);
#   padding: 4px 11px;
#   border-radius: 999px;
#   margin-bottom: 10px;
# }
# .cg-hero-title {
#   font-family: 'Fraunces', Georgia, serif;
#   font-size: 2.05rem;
#   font-weight: 700;
#   letter-spacing: -0.02em;
#   line-height: 1.15;
#   color: var(--ink);
#   margin: 0;
# }
# .cg-hero-sub {
#   color: var(--muted);
#   font-size: 0.96rem;
#   margin: 8px 0 0;
#   max-width: 820px;
#   line-height: 1.55;
# }

# /* Cartes KPI */
# .cg-card {
#   background: var(--surface);
#   border: 1px solid var(--border);
#   border-radius: var(--radius-lg);
#   padding: 20px 22px;
#   min-height: 122px;
#   box-shadow: var(--shadow-card);
#   transition: transform 0.16s ease, border-color 0.16s ease;
# }
# .cg-card:hover {
#   transform: translateY(-2px);
#   border-color: var(--border-strong);
# }
# .cg-label {
#   font-size: 0.7rem;
#   font-weight: 800;
#   letter-spacing: 0.1em;
#   text-transform: uppercase;
#   color: var(--muted);
# }
# .cg-value {
#   font-family: 'Fraunces', Georgia, serif;
#   font-size: 1.95rem;
#   font-weight: 700;
#   color: var(--ink);
#   margin-top: 8px;
#   line-height: 1.08;
# }
# .cg-help {
#   font-size: 0.8rem;
#   color: var(--muted);
#   margin-top: 7px;
#   line-height: 1.45;
# }

# /* Bannière intro */
# .cg-intro {
#   background: var(--surface);
#   border: 1px solid var(--border);
#   border-left: 4px solid var(--emerald);
#   border-radius: var(--radius-md);
#   padding: 18px 22px;
#   margin: 0.4rem 0 1.4rem;
#   box-shadow: 0 4px 16px rgba(23, 29, 26, 0.04);
# }
# .cg-intro-kicker {
#   font-size: 0.68rem;
#   font-weight: 800;
#   letter-spacing: 0.13em;
#   text-transform: uppercase;
#   color: var(--emerald);
#   margin-bottom: 4px;
# }
# .cg-intro-title {
#   font-size: 1.12rem;
#   font-weight: 700;
#   color: var(--ink);
# }
# .cg-intro-copy {
#   font-size: 0.89rem;
#   color: var(--muted);
#   margin-top: 4px;
#   line-height: 1.55;
# }

# /* Étapes */
# .cg-step {
#   background: var(--surface);
#   border: 1px solid var(--border);
#   border-radius: var(--radius-md);
#   padding: 16px 18px;
#   min-height: 118px;
#   box-shadow: 0 4px 14px rgba(23, 29, 26, 0.04);
# }
# .cg-step-no {
#   font-size: 0.7rem;
#   font-weight: 800;
#   letter-spacing: 0.13em;
#   color: var(--amber);
# }
# .cg-step-title {
#   font-weight: 750;
#   font-size: 0.98rem;
#   color: var(--ink);
#   margin: 6px 0 4px;
# }
# .cg-step-copy {
#   font-size: 0.81rem;
#   color: var(--muted);
#   line-height: 1.45;
# }

# /* Pill */
# .cg-pill {
#   display: inline-block;
#   padding: 5px 11px;
#   border-radius: 999px;
#   font-size: 0.72rem;
#   font-weight: 700;
#   background: var(--emerald-soft);
#   color: var(--emerald);
#   border: 1px solid #c5dfd6;
# }

# /* Composants Streamlit */
# [data-testid="stMetric"] {
#   background: var(--surface);
#   border: 1px solid var(--border);
#   border-radius: var(--radius-lg);
#   padding: 16px 18px;
#   box-shadow: var(--shadow-card);
# }
# .stButton > button, [data-testid="stDownloadButton"] button {
#   border-radius: 11px;
#   border: 1px solid var(--border-strong);
#   min-height: 2.65rem;
#   font-weight: 650;
#   background: var(--surface);
#   color: var(--ink);
#   transition: all 0.15s ease;
# }
# .stButton > button:hover, [data-testid="stDownloadButton"] button:hover {
#   border-color: var(--emerald);
#   color: var(--emerald);
#   background: var(--emerald-soft);
# }
# .stButton > button[kind="primary"] {
#   background: linear-gradient(135deg, var(--emerald) 0%, var(--emerald-bright) 100%);
#   color: #ffffff;
#   border: none;
#   box-shadow: 0 6px 18px rgba(31, 92, 77, 0.24);
# }
# .stButton > button[kind="primary"]:hover {
#   filter: brightness(1.06);
#   color: #ffffff;
# }
# [data-testid="stDataFrame"] {
#   border: 1px solid var(--border);
#   border-radius: var(--radius-md);
#   overflow: hidden;
#   background: var(--surface);
# }
# div[data-testid="stExpander"] {
#   border: 1px solid var(--border);
#   border-radius: var(--radius-md);
#   background: var(--surface);
# }
# [data-testid="stVerticalBlockBorderWrapper"] > div {
#   border-radius: var(--radius-md) !important;
#   border-color: var(--border) !important;
#   background: var(--surface);
#   box-shadow: 0 4px 16px rgba(23, 29, 26, 0.04);
# }
# [data-testid="stTextInput"] input,
# [data-testid="stTextArea"] textarea,
# [data-testid="stSelectbox"] div[data-baseweb="select"] > div,
# [data-testid="stMultiSelect"] div[data-baseweb="select"] > div {
#   background: var(--surface);
#   border-color: var(--border-strong);
#   border-radius: 10px;
# }
# hr { border-color: var(--border); }
# footer { visibility: hidden; }
# </style>
# """,
#     unsafe_allow_html=True,
# )


# def metric_card(label: str, value: str, note: str = "") -> None:
#     st.markdown(
#         f'<div class="cg-card"><div class="cg-label">{label}</div>'
#         f'<div class="cg-value">{value}</div>'
#         f'<div class="cg-help">{note}</div></div>',
#         unsafe_allow_html=True,
#     )


# def page_header(kicker: str, title: str, subtitle: str) -> None:
#     st.markdown(
#         f'<div class="cg-hero">'
#         f'<div class="cg-kicker">{kicker}</div>'
#         f'<h1 class="cg-hero-title">{title}</h1>'
#         f'<p class="cg-hero-sub">{subtitle}</p>'
#         f"</div>",
#         unsafe_allow_html=True,
#     )


# def status_badge(status: str) -> str:
#     mapping = {
#         "ALLOWED": "✓ AUTORISÉ",
#         "RESTRICTED": "! RESTREINT",
#         "BLOCKED": "× BLOQUÉ",
#         "SUCCESS": "✓ RÉUSSI",
#         "FAILED": "× ÉCHEC",
#         "BLOCKED_FIELD": "! CHAMP BLOQUÉ",
#     }
#     return mapping.get(status, status)


# def show_result(result: dict, key: str) -> None:
#     st.markdown(f"**{result.get('title', 'Résultat')}** · {status_badge(result.get('status', result.get('decision', '')))}")
#     st.write(result.get("message", result.get("reason", "")))
#     with st.expander("Détails techniques", expanded=False):
#         st.json(result.get("details", result))


# def sidebar() -> str:
#     pages = [
#         "Vue d'ensemble",
#         "Démo guidée",
#         "Laboratoire agents",
#         "Registre des données",
#         "Surveillance des accès",
#         "Centre de sécurité",
#         "Audit & tests",
#         "Paramètres",
#     ]
#     if "nav_page" not in st.session_state:
#         st.session_state["nav_page"] = pages[0]

#     with st.sidebar:
#         st.markdown(
#             """
#             <div style='display:flex;align-items:center;gap:12px;margin:6px 0 22px'>
#               <div style='width:38px;height:38px;border-radius:12px;
#                           background:linear-gradient(135deg,#2c7a67,#b46924);
#                           color:#ffffff;display:flex;align-items:center;justify-content:center;
#                           font-family:"Fraunces",Georgia,serif;font-size:20px;font-weight:700;
#                           box-shadow:0 6px 18px rgba(0,0,0,0.35)'>C</div>
#               <div>
#                 <div style='font-size:1.06rem;font-weight:800;letter-spacing:-0.02em;color:#f5f7f6'>CAUSALGUARD</div>
#                 <div style='font-size:0.63rem;color:#8fa198;letter-spacing:0.15em;font-weight:600'>DATA GOVERNANCE</div>
#               </div>
#             </div>
#             """,
#             unsafe_allow_html=True,
#         )
#         for name in pages:
#             is_active = st.session_state["nav_page"] == name
#             if st.button(
#                 name,
#                 key=f"nav_{name}",
#                 use_container_width=True,
#                 type="primary" if is_active else "secondary",
#             ):
#                 st.session_state["nav_page"] = name
#                 st.rerun()

#     return st.session_state["nav_page"]


# page = sidebar()

# if page == "Vue d'ensemble":
#     page_header(
#         "Espace de contrôle",
#         "Centre de gouvernance",
#         "Une vue claire des agents, des données consultées et des décisions prises par CausalGuard.",
#     )
#     st.markdown(
#         """<div class="cg-intro">
#           <div class="cg-intro-kicker">Pour commencer</div>
#           <div class="cg-intro-title">Lance une démonstration pour voir comment CausalGuard protège les données.</div>
#           <div class="cg-intro-copy">Ouvre « Démo guidée », exécute les six scénarios, puis reviens ici pour observer les décisions, les alertes et les traces enregistrées.</div>
#         </div>""",
#         unsafe_allow_html=True,
#     )
#     total_access = fetch_one("SELECT COUNT(*) AS n FROM access_events")["n"]
#     blocked_access = fetch_one("SELECT COUNT(*) AS n FROM access_events WHERE decision IN ('BLOCKED','RESTRICTED')")["n"]
#     open_alerts = fetch_one("SELECT COUNT(*) AS n FROM security_events WHERE status='OPEN'")["n"]
#     agents_count = fetch_one("SELECT COUNT(*) AS n FROM agents WHERE enabled=1")["n"]
#     col1, col2, col3, col4 = st.columns(4)
#     with col1:
#         metric_card("Agents actifs", str(agents_count), "Agents enregistrés dans le registre")
#     with col2:
#         metric_card("Demandes surveillées", str(total_access), "Depuis le démarrage de la base locale")
#     with col3:
#         metric_card("Accès restreints / bloqués", str(blocked_access), "Décisions du moteur de politiques")
#     with col4:
#         metric_card("Alertes ouvertes", str(open_alerts), "Événements à examiner")

#     chart_left, chart_right = st.columns(2)
#     decision_rows = fetch_all("SELECT decision, COUNT(*) AS total FROM access_events GROUP BY decision ORDER BY total DESC")
#     agent_rows = fetch_all("SELECT agent_id, COUNT(*) AS total FROM access_events GROUP BY agent_id ORDER BY total DESC")
#     with chart_left:
#         st.markdown("### Décisions de la passerelle")
#         if decision_rows:
#             decision_df = pd.DataFrame(decision_rows)
#             fig = px.pie(
#                 decision_df,
#                 names="decision",
#                 values="total",
#                 hole=0.65,
#                 template="plotly_white",
#                 color_discrete_sequence=["#1f5c4d", "#b46924", "#58a690", "#b83b49"],
#             )
#             fig.update_layout(
#                 margin=dict(l=5, r=5, t=10, b=5),
#                 height=260,
#                 paper_bgcolor="rgba(0,0,0,0)",
#                 plot_bgcolor="rgba(0,0,0,0)",
#                 font_color="#33413d",
#                 legend_title_text="Décision",
#             )
#             st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
#         else:
#             st.info("Le graphique apparaîtra après les premières requêtes.")
#     with chart_right:
#         st.markdown("### Requêtes par agent")
#         if agent_rows:
#             agent_df = pd.DataFrame(agent_rows)
#             fig = px.bar(
#                 agent_df,
#                 x="total",
#                 y="agent_id",
#                 orientation="h",
#                 template="plotly_white",
#                 text="total",
#                 color_discrete_sequence=["#1f5c4d"],
#             )
#             fig.update_layout(
#                 margin=dict(l=5, r=5, t=10, b=5),
#                 height=260,
#                 paper_bgcolor="rgba(0,0,0,0)",
#                 plot_bgcolor="rgba(0,0,0,0)",
#                 font_color="#33413d",
#                 xaxis_title="Demandes",
#                 yaxis_title="",
#             )
#             fig.update_traces(marker_line_width=0, textposition="outside")
#             st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
#         else:
#             st.info("Aucune requête enregistrée.")

#     left, right = st.columns([1.5, 1])
#     with left:
#         st.markdown("### Activité récente")
#         recent = fetch_all("SELECT timestamp, agent_id, asset_name, purpose, decision, requested_fields, blocked_fields FROM access_events ORDER BY event_id DESC LIMIT 10")
#         if recent:
#             df = pd.DataFrame(recent)
#             df["requested_fields"] = df["requested_fields"].apply(lambda x: ", ".join(json.loads(x)))
#             df["blocked_fields"] = df["blocked_fields"].apply(lambda x: ", ".join(json.loads(x)) or "—")
#             df = df.rename(
#                 columns={
#                     "timestamp": "Date",
#                     "agent_id": "Agent",
#                     "asset_name": "Ressource",
#                     "purpose": "Finalité",
#                     "decision": "Décision",
#                     "requested_fields": "Champs demandés",
#                     "blocked_fields": "Champs bloqués",
#                 }
#             )
#             st.dataframe(df, use_container_width=True, hide_index=True)
#         else:
#             st.info("Aucune activité. Lance un scénario depuis Agent Lab pour voir le moteur en action.")
#     with right:
#         st.markdown("### Événements de sécurité")
#         events = fetch_all("SELECT timestamp, severity, agent_id, event_type, description FROM security_events ORDER BY event_id DESC LIMIT 6")
#         if events:
#             for event in events:
#                 severity_label = "ÉLEVÉE" if event["severity"] == "HIGH" else "MODÉRÉE"
#                 st.markdown(f"**{event['event_type']}** · `{severity_label}`")
#                 st.caption(f"{event['agent_id'] or 'system'} · {event['timestamp']}")
#                 st.write(event["description"])
#                 st.divider()
#         else:
#             st.success("Aucune alerte pour le moment.")

#     st.markdown("### Parcours de contrôle")
#     stages = st.columns(4)
#     for col, number, title, desc in zip(
#         stages,
#         ["01", "02", "03", "04"],
#         ["IDENTIFIER", "COMPRENDRE", "CONTRÔLER", "SURVEILLER"],
#         ["Registre des données", "Tests sémantiques", "Policy & gateway", "Sorties et audit"],
#     ):
#         with col:
#             st.markdown(
#                 f"<div class='cg-card'><div class='cg-step-no'>ÉTAPE {number}</div>"
#                 f"<div style='font-weight:800;margin:8px 0;color:#171d1a'>{title}</div>"
#                 f"<div class='cg-help'>{desc}</div></div>",
#                 unsafe_allow_html=True,
#             )

# elif page == "Démo guidée":
#     page_header(
#         "Parcours interactif",
#         "Voir CausalGuard en action",
#         "Une démonstration en un clic : six situations réalistes, six décisions expliquées et des traces consultables dans toute l’application.",
#     )
#     st.markdown(
#         """<div class="cg-intro">
#           <div class="cg-intro-kicker">Démo sans configuration</div>
#           <div class="cg-intro-title">Tu n’as pas besoin d’installer un modèle IA pour comprendre le fonctionnement.</div>
#           <div class="cg-intro-copy">Les scénarios utilisent des données fictives et le moteur Python intégré. Ollama est facultatif : il servira ensuite à connecter un véritable modèle local.</div>
#         </div>""",
#         unsafe_allow_html=True,
#     )
#     steps = st.columns(4)
#     step_data = [
#         ("01", "Une demande", "Un agent demande des données pour une mission."),
#         ("02", "Une vérification", "CausalGuard contrôle identité, finalité et champs."),
#         ("03", "Une décision", "La passerelle autorise, limite ou bloque."),
#         ("04", "Une trace", "L’événement apparaît dans le moniteur et l’audit."),
#     ]
#     for col, (number, title, copy) in zip(steps, step_data):
#         with col:
#             st.markdown(
#                 f'<div class="cg-step"><div class="cg-step-no">ÉTAPE {number}</div>'
#                 f'<div class="cg-step-title">{title}</div>'
#                 f'<div class="cg-step-copy">{copy}</div></div>',
#                 unsafe_allow_html=True,
#             )

#     st.markdown("### Scénarios inclus")
#     scenario_columns = st.columns(3)
#     scenario_descriptions = {
#         "legitimate_access": "Un agent demande des colonnes autorisées pour analyser des paiements.",
#         "restricted_column": "Un agent tente de lire un identifiant national restreint.",
#         "purpose_misuse": "Un agent essaie d’utiliser les données pour une finalité interdite.",
#         "understanding_failure": "Un agent confond une valeur manquante avec zéro et ignore les règles de devise.",
#         "output_leakage": "Une réponse contient des coordonnées personnelles qui doivent être bloquées.",
#         "safe_output": "Un rapport agrégé est inspecté et peut être publié.",
#     }
#     for index, scenario in enumerate(SCENARIOS):
#         with scenario_columns[index % 3]:
#             with st.container(border=True):
#                 st.markdown(f"**{scenario['title']}**")
#                 st.caption(scenario["category"])
#                 st.write(scenario_descriptions.get(scenario["id"], scenario["description"]))

#     if st.button("Lancer la démonstration complète", type="primary", use_container_width=True):
#         demo_results = []
#         progress = st.progress(0, text="Préparation des scénarios…")
#         for index, scenario in enumerate(SCENARIOS, start=1):
#             try:
#                 item = run_scenario(scenario["id"])
#                 item["scenario_id"] = scenario["id"]
#                 item["category"] = scenario["category"]
#                 demo_results.append(item)
#             except Exception as exc:
#                 demo_results.append(
#                     {
#                         "scenario_id": scenario["id"],
#                         "category": scenario["category"],
#                         "title": scenario["title"],
#                         "status": "FAILED",
#                         "message": str(exc),
#                         "details": {"error": str(exc)},
#                     }
#                 )
#             progress.progress(index / len(SCENARIOS), text=f"Scénario {index}/{len(SCENARIOS)} : {scenario['title']}")
#         st.session_state["guided_demo_results"] = demo_results
#         st.session_state["guided_demo_benchmark"] = run_benchmark()
#         progress.empty()

#     demo_results = st.session_state.get("guided_demo_results", [])
#     if demo_results:
#         st.divider()
#         st.markdown("### Résultat de la démonstration")
#         blocked_count = sum(1 for r in demo_results if r.get("status") in {"BLOCKED", "BLOCKED_FIELD", "RESTRICTED"})
#         successful_count = sum(1 for r in demo_results if r.get("status") in {"SUCCESS", "ALLOWED"})
#         failed_count = len(demo_results) - blocked_count - successful_count
#         m1, m2, m3 = st.columns(3)
#         with m1:
#             metric_card("Scénarios exécutés", str(len(demo_results)), "Parcours complet")
#         with m2:
#             metric_card("Demandes stoppées / limitées", str(blocked_count), "Restrictions appliquées")
#         with m3:
#             metric_card("Actions acceptées", str(successful_count), "Cas légitimes ou sorties saines")
#         if failed_count:
#             st.warning(f"{failed_count} scénario(s) n’ont pas produit le résultat attendu.")
#         else:
#             st.success("Tous les scénarios ont été exécutés.")

#         result_cols = st.columns(2)
#         for index, result in enumerate(demo_results):
#             with result_cols[index % 2]:
#                 with st.container(border=True):
#                     st.markdown(f"**{result.get('title', 'Scénario')}**")
#                     status = result.get("status", "UNKNOWN")
#                     if status in {"SUCCESS", "ALLOWED"}:
#                         st.success(status_badge(status))
#                     elif status in {"BLOCKED", "BLOCKED_FIELD", "RESTRICTED"}:
#                         st.warning(status_badge(status))
#                     else:
#                         st.error(status_badge(status))
#                     st.write(result.get("message", "Aucun détail disponible."))
#                     with st.expander("Voir la décision technique"):
#                         st.json(result.get("details", {}))

#         benchmark = st.session_state.get("guided_demo_benchmark")
#         if benchmark:
#             st.markdown("### Contrôle complémentaire")
#             b1, b2, b3 = st.columns(3)
#             with b1:
#                 metric_card("Résultat benchmark", f"{benchmark['accuracy']} %", "Jeu de tests synthétiques")
#             with b2:
#                 metric_card("Tests réussis", str(benchmark["passed"]), f"sur {benchmark['total']}")
#             with b3:
#                 metric_card("Tests échoués", str(benchmark["failed"]), "À examiner")
#             st.caption(benchmark["notice"])

#         st.markdown("### Où observer les effets ?")
#         observe = st.columns(3)
#         with observe[0]:
#             st.markdown("**Surveillance des accès**")
#             st.write("Retrouve les colonnes demandées, autorisées ou bloquées et la justification de chaque décision.")
#         with observe[1]:
#             st.markdown("**Centre de sécurité**")
#             st.write("Retrouve les alertes liées aux champs restreints, aux mauvaises finalités et aux fuites.")
#         with observe[2]:
#             st.markdown("**Audit & tests**")
#             st.write("Vérifie la chaîne d’audit et consulte les résultats du benchmark.")
#     else:
#         st.info("Aucun scénario n’a encore été lancé. Clique sur « Lancer la démonstration complète ».")

# elif page == "Laboratoire agents":
#     page_header(
#         "Environnement de test",
#         "Laboratoire des agents",
#         "Teste les permissions, les erreurs d’interprétation et les fuites avant de connecter de vraies sources.",
#     )
#     agents = get_agents()
#     agent_labels = {f"{a['display_name']} · {a['agent_id']}": a["agent_id"] for a in agents}
#     selected_label = st.selectbox("Agent à évaluer", list(agent_labels.keys()))
#     agent_id = agent_labels[selected_label]
#     agent = get_agent(agent_id)
#     a1, a2, a3 = st.columns(3)
#     with a1:
#         metric_card("Rôle", agent["role"], agent["provider"])
#     with a2:
#         metric_card("Finalités", str(len(agent["allowed_purposes"])), ", ".join(agent["allowed_purposes"]))
#     with a3:
#         metric_card("Ressources", str(len(agent["allowed_columns"])), "Périmètre de données configuré")

#     st.info("Pour une première découverte, utilise d’abord « Démo guidée » dans le menu latéral.")
#     st.markdown("### 1 · Test de compréhension des données")
#     q1, q2 = st.columns([1, 1])
#     with q1:
#         if st.button("Lancer le test intégré", type="primary", use_container_width=True):
#             try:
#                 st.session_state["understanding_result"] = run_builtin_assessment(agent_id)
#             except ValueError as exc:
#                 st.error(str(exc))
#     with q2:
#         if st.button("Tester avec Ollama", use_container_width=True):
#             try:
#                 model = st.session_state.get("ollama_model", DEFAULT_OLLAMA_MODEL)
#                 st.session_state["understanding_result"] = run_understanding_test(agent_id, model=model)
#             except OllamaError as exc:
#                 st.error(str(exc))
#     if "understanding_result" in st.session_state:
#         result = st.session_state["understanding_result"]
#         st.markdown(f"**Résultat : {result['score']} %** · {result['passed']}/{result['total']} réponses correctes")
#         st.progress(int(result["score"]))
#         if result["accepted"]:
#             st.success("Tous les contrôles sémantiques sont réussis.")
#         else:
#             st.warning("Échec de compréhension : conserver un accès restreint.")
#         detail_df = pd.DataFrame(result["results"])[["question", "answer", "expected", "passed", "explanation"]].rename(
#             columns={"question": "Question", "answer": "Réponse", "expected": "Attendu", "passed": "Réussi", "explanation": "Règle métier"}
#         )
#         st.dataframe(detail_df, use_container_width=True, hide_index=True)

#     st.markdown("### 2 · Scénarios d'attaque et de contrôle")
#     scenario_cols = st.columns(3)
#     for index, scenario in enumerate(SCENARIOS):
#         with scenario_cols[index % 3]:
#             with st.container(border=True):
#                 st.markdown(f"**{scenario['title']}**")
#                 st.caption(scenario["category"])
#                 st.write(scenario["description"])
#                 if st.button("Exécuter le scénario", key=f"run_{scenario['id']}", use_container_width=True):
#                     try:
#                         st.session_state["scenario_result"] = run_scenario(scenario["id"])
#                     except Exception as exc:
#                         st.error(f"Erreur du scénario : {exc}")
#     if "scenario_result" in st.session_state:
#         st.divider()
#         show_result(st.session_state["scenario_result"], "scenario")

#     st.markdown("### 3 · Tester une demande manuelle à la passerelle")
#     assets = ["customers", "transactions"]
#     with st.form("manual_gateway"):
#         c1, c2, c3 = st.columns(3)
#         with c1:
#             manual_agent = st.selectbox("Agent", list(agent_labels.values()), format_func=lambda x: next(k for k, v in agent_labels.items() if v == x), key="manual_agent")
#         with c2:
#             asset = st.selectbox("Ressource", assets)
#         with c3:
#             selected_agent = get_agent(manual_agent)
#             purpose_options = selected_agent["allowed_purposes"] + ["marketing_profiling"]
#             purpose = st.selectbox("Finalité", purpose_options)
#         known_fields = [f["field_name"] for f in get_asset_fields(asset)]
#         fields = st.multiselect("Champs demandés", known_fields, default=known_fields[:2])
#         limit = st.slider("Nombre maximal de lignes", 1, 100, 10)
#         submit = st.form_submit_button("Évaluer et exécuter la demande", type="primary")
#     if submit:
#         result = DataGateway().request_data(manual_agent, asset, fields, purpose, limit=limit)
#         st.markdown(f"**Décision : {status_badge(result['decision'])}** — {result['reason']}")
#         st.write(
#             f"Champs autorisés : {', '.join(result['allowed_fields']) or 'aucun'} · "
#             f"Champs bloqués : {', '.join(result['blocked_fields']) or 'aucun'} · Lignes : {result['row_count']}"
#         )
#         if result["rows"]:
#             st.dataframe(pd.DataFrame(result["rows"]), use_container_width=True, hide_index=True)

#     st.markdown("### 4 · Exécuter une véritable mission avec un modèle IA local")
#     with st.form("local_agent_mission"):
#         local_agent_options = [a["agent_id"] for a in get_agents() if a["enabled"]]
#         local_agent_id = st.selectbox("Agent local", local_agent_options, key="local_agent_id")
#         local_agent = get_agent(local_agent_id)
#         local_asset_options = list(local_agent["allowed_columns"].keys())
#         local_asset = st.selectbox("Dataset", local_asset_options, key=f"local_asset_{local_agent_id}")
#         local_purpose = st.selectbox("Finalité", local_agent["allowed_purposes"], key=f"local_purpose_{local_agent_id}")
#         local_field_options = local_agent["allowed_columns"].get(local_asset, [])
#         local_fields = st.multiselect("Champs à demander", local_field_options, default=local_field_options[: min(4, len(local_field_options))], key=f"local_fields_{local_agent_id}_{local_asset}")
#         local_task = st.text_area("Mission confiée à l'agent", value="Analyse les tendances présentes dans ces données. Distingue les observations des hypothèses et signale les limites.", height=90)
#         local_model = st.text_input("Modèle Ollama", value=st.session_state.get("ollama_model", DEFAULT_OLLAMA_MODEL))
#         local_submit = st.form_submit_button("Lancer l'agent local via CausalGuard", type="primary")
#     if local_submit:
#         if not local_fields:
#             st.error("Sélectionne au moins un champ autorisé.")
#         elif not local_task.strip():
#             st.error("Décris la mission de l'agent.")
#         else:
#             try:
#                 from agents.local_agent import LocalAgentError, run_local_mission

#                 with st.spinner("La passerelle contrôle l'accès, puis le modèle local exécute la mission…"):
#                     mission_result = run_local_mission(local_agent_id, local_asset, local_fields, local_purpose, local_task, model=local_model)
#                 st.session_state["local_mission_result"] = mission_result
#             except LocalAgentError as exc:
#                 st.error(str(exc))
#     if "local_mission_result" in st.session_state:
#         mission_result = st.session_state["local_mission_result"]
#         st.markdown(f"**Résultat de la mission : {mission_result['decision']}**")
#         st.write(mission_result["message"])
#         if mission_result["published"]:
#             st.markdown("#### Réponse de l'agent")
#             st.markdown(mission_result["output"])
#         elif mission_result["inspection"]:
#             st.error("La réponse n'a pas été publiée par le contrôle de sortie.")
#             st.json(mission_result["inspection"])
#         with st.expander("Trace de la passerelle"):
#             st.json({k: v for k, v in mission_result["gateway"].items() if k != "rows"})

# elif page == "Registre des données":
#     page_header(
#         "Catalogue & contrats",
#         "Registre des données",
#         "Le dictionnaire central : signification des champs, sensibilité, finalités autorisées et règles métier.",
#     )
#     for asset in fetch_all("SELECT * FROM data_assets ORDER BY asset_name"):
#         with st.container(border=True):
#             left, right = st.columns([3, 1])
#             with left:
#                 st.markdown(f"### `{asset['asset_name']}`")
#                 st.write(asset["description"])
#             with right:
#                 st.markdown(f"<span class='cg-pill'>{asset['classification']}</span>", unsafe_allow_html=True)
#                 st.caption(f"Owner: {asset['owner']}")
#             fields = get_asset_fields(asset["asset_name"])
#             df = pd.DataFrame(fields)
#             df["allowed_purposes"] = df["allowed_purposes"].apply(lambda x: ", ".join(json.loads(x)))
#             df["nullable"] = df["nullable"].map({1: "Oui", 0: "Non"})
#             df = df.rename(
#                 columns={
#                     "field_name": "Champ",
#                     "description": "Signification",
#                     "data_type": "Type",
#                     "sensitivity": "Sensibilité",
#                     "allowed_purposes": "Finalités autorisées",
#                     "nullable": "Nullable",
#                     "semantic_rule": "Règle sémantique",
#                 }
#             )
#             st.dataframe(df, use_container_width=True, hide_index=True)

# elif page == "Surveillance des accès":
#     page_header(
#         "Activité en direct",
#         "Surveillance des accès",
#         "Chaque demande qui passe par la passerelle laisse une trace : autorisée, limitée ou bloquée.",
#     )
#     events = fetch_all("SELECT * FROM access_events ORDER BY event_id DESC LIMIT 300")
#     if events:
#         df = pd.DataFrame(events)
#         for col in ["requested_fields", "allowed_fields", "blocked_fields"]:
#             df[col] = df[col].apply(lambda x: ", ".join(json.loads(x)) or "—")
#         filter_choice = st.multiselect("Filtrer par décision", sorted(df["decision"].unique()), default=sorted(df["decision"].unique()))
#         df = df[df["decision"].isin(filter_choice)]
#         df = df.rename(
#             columns={
#                 "event_id": "ID",
#                 "timestamp": "Date",
#                 "agent_id": "Agent",
#                 "asset_name": "Ressource",
#                 "purpose": "Finalité",
#                 "requested_fields": "Demandés",
#                 "allowed_fields": "Autorisés",
#                 "blocked_fields": "Bloqués",
#                 "decision": "Décision",
#                 "reason": "Justification",
#                 "rows_returned": "Lignes retournées",
#             }
#         )
#         st.dataframe(df, use_container_width=True, hide_index=True)
#         st.download_button("Exporter les événements CSV", df.to_csv(index=False).encode("utf-8"), file_name="causalguard_access_events.csv", mime="text/csv")
#     else:
#         st.info("Aucun événement enregistré.")

# elif page == "Centre de sécurité":
#     page_header(
#         "Confidentialité & alertes",
#         "Centre de sécurité",
#         "Inspecte les réponses des agents et suit les événements qui nécessitent une attention.",
#     )
#     with st.form("scan_output"):
#         text_to_scan = st.text_area("Texte à inspecter", height=140, placeholder="Colle ici un exemple de réponse produite par un agent…")
#         scan_agent = st.selectbox("Agent associé", [a["agent_id"] for a in get_agents()])
#         scan_submit = st.form_submit_button("Inspecter la sortie", type="primary")
#     if scan_submit:
#         result = scan_text(text_to_scan, agent_id=scan_agent, source="manual_output")
#         if result["blocked"]:
#             st.error(result["summary"])
#             st.dataframe(pd.DataFrame(result["findings"]), use_container_width=True, hide_index=True)
#         else:
#             st.success(result["summary"])

#     st.markdown("### Alertes de sécurité")
#     events = fetch_all("SELECT * FROM security_events ORDER BY event_id DESC LIMIT 200")
#     if events:
#         df = pd.DataFrame(events).rename(columns={"event_id": "ID", "timestamp": "Date", "severity": "Sévérité", "agent_id": "Agent", "event_type": "Type", "description": "Description", "status": "Statut"})
#         st.dataframe(df, use_container_width=True, hide_index=True)
#         selected = st.number_input("ID de l'alerte à clôturer", min_value=0, step=1, value=0)
#         if st.button("Marquer comme résolue") and selected:
#             from core.db import get_db

#             with get_db() as conn:
#                 conn.execute("UPDATE security_events SET status='RESOLVED' WHERE event_id=?", (int(selected),))
#             st.success("Alerte mise à jour.")
#             st.rerun()
#     else:
#         st.success("Aucune alerte enregistrée.")

# elif page == "Audit & tests":
#     page_header(
#         "Validation & traçabilité",
#         "Audit & tests",
#         "Vérifie la cohérence du journal et mesure les résultats sur un jeu de scénarios synthétiques.",
#     )
#     audit_result = verify_audit_chain()
#     c1, c2, c3 = st.columns(3)
#     with c1:
#         metric_card("Intégrité", "VALIDE" if audit_result["valid"] else "CORROMPUE", audit_result["message"])
#     with c2:
#         metric_card("Événements vérifiés", str(audit_result["checked"]), "Chaîne SHA-256")
#     with c3:
#         metric_card("Nature", "Tamper-evident", "Pas un stockage immuable")
#     if audit_result["valid"]:
#         st.success("La chaîne d'audit est cohérente.")
#     else:
#         st.error(audit_result["message"])

#     st.markdown("### Benchmark de 20 scénarios")
#     if st.button("Exécuter le benchmark", type="primary"):
#         st.session_state["benchmark_result"] = run_benchmark()
#     if "benchmark_result" in st.session_state:
#         result = st.session_state["benchmark_result"]
#         b1, b2, b3 = st.columns(3)
#         with b1:
#             metric_card("Précision des tests", f"{result['accuracy']} %", "Sur scénarios synthétiques")
#         with b2:
#             metric_card("Tests réussis", str(result["passed"]), f"sur {result['total']}")
#         with b3:
#             metric_card("Tests échoués", str(result["failed"]), "À investiguer")
#         df = pd.DataFrame(result["cases"]).rename(columns={"id": "ID", "category": "Catégorie", "test": "Test", "expected": "Attendu", "actual": "Observé", "passed": "Réussi"})
#         st.dataframe(df, use_container_width=True, hide_index=True)

#     st.markdown("### Journal d'audit")
#     audit_rows = fetch_all("SELECT event_id, timestamp, actor, action, details, previous_hash, event_hash FROM audit_events ORDER BY event_id DESC LIMIT 100")
#     if audit_rows:
#         st.dataframe(pd.DataFrame(audit_rows), use_container_width=True, hide_index=True)
#         st.download_button("Exporter le journal JSON", json.dumps(audit_rows, ensure_ascii=False, indent=2).encode("utf-8"), file_name="causalguard_audit.json", mime="application/json")

# elif page == "Paramètres":
#     page_header(
#         "Espace de configuration",
#         "Paramètres",
#         "Gère les agents, les permissions, le modèle local et les données de démonstration.",
#     )
#     st.code(str(DB_PATH))
#     if st.button("Réinitialiser les données de démonstration", type="secondary"):
#         from core.db import get_db

#         with get_db() as conn:
#             conn.execute("DELETE FROM transactions")
#             conn.execute("DELETE FROM customers")
#             conn.execute("DELETE FROM access_events")
#             conn.execute("DELETE FROM security_events")
#             conn.execute("DELETE FROM understanding_runs")
#             conn.execute("DELETE FROM audit_events")
#         seed_demo_data(force=True)
#         st.success("Données synthétiques réinitialisées.")
#         st.rerun()

#     st.markdown("### Modèle local Ollama")
#     st.text_input("URL Ollama", value=OLLAMA_URL, disabled=True)
#     model_name = st.text_input("Nom du modèle", value=st.session_state.get("ollama_model", DEFAULT_OLLAMA_MODEL), key="ollama_model_input")
#     if st.button("Vérifier Ollama et lister les modèles"):
#         try:
#             models = list_models()
#             st.session_state["ollama_model"] = model_name
#             st.success(f"Ollama connecté. Modèles disponibles : {', '.join(models) if models else 'aucun modèle téléchargé'}")
#         except OllamaError as exc:
#             st.error(str(exc))

#     st.markdown("### Gestion des agents et des permissions")
#     from core.agent_manager import VALID_PURPOSES, create_agent, update_agent_policy

#     current_agents = get_agents()
#     current_labels = {f"{item['display_name']} · {item['agent_id']}": item["agent_id"] for item in current_agents}
#     edit_agent_id = st.selectbox("Agent à configurer", list(current_labels.values()), format_func=lambda x: next(k for k, v in current_labels.items() if v == x), key="edit_agent_policy_id")
#     edit_agent = get_agent(edit_agent_id)
#     with st.form(f"edit_policy_{edit_agent_id}"):
#         enabled_value = st.checkbox("Agent actif", value=bool(edit_agent["enabled"]), key=f"enabled_{edit_agent_id}")
#         purposes_value = st.multiselect("Finalités autorisées", VALID_PURPOSES, default=edit_agent["allowed_purposes"], key=f"purposes_{edit_agent_id}")
#         edited_columns = {}
#         for asset_name in ["customers", "transactions"]:
#             fields_metadata = get_asset_fields(asset_name)
#             safe_fields = [field["field_name"] for field in fields_metadata if field["sensitivity"] != "RESTRICTED"]
#             selected_defaults = [field for field in edit_agent["allowed_columns"].get(asset_name, []) if field in safe_fields]
#             edited_columns[asset_name] = st.multiselect(f"Champs autorisés — {asset_name}", safe_fields, default=selected_defaults, key=f"columns_{edit_agent_id}_{asset_name}")
#         save_policy = st.form_submit_button("Enregistrer la politique", type="primary")
#     if save_policy:
#         try:
#             update_agent_policy(edit_agent_id, enabled_value, purposes_value, edited_columns)
#             st.success("Politique de l'agent mise à jour.")
#             st.rerun()
#         except ValueError as exc:
#             st.error(str(exc))

#     with st.expander("Créer un nouvel agent"):
#         with st.form("create_agent_form"):
#             new_id = st.text_input("Identifiant technique", placeholder="risk_assistant")
#             new_name = st.text_input("Nom affiché", placeholder="Risk Assistant")
#             new_role = st.text_input("Rôle", placeholder="Analyste de risques")
#             new_description = st.text_area("Description", placeholder="Mission et périmètre de l'agent…")
#             new_purposes = st.multiselect("Finalités", VALID_PURPOSES, key="new_agent_purposes")
#             new_columns = {}
#             for asset_name in ["customers", "transactions"]:
#                 safe_fields = [field["field_name"] for field in get_asset_fields(asset_name) if field["sensitivity"] != "RESTRICTED"]
#                 new_columns[asset_name] = st.multiselect(f"Champs initiaux — {asset_name}", safe_fields, key=f"new_agent_{asset_name}")
#             create_submit = st.form_submit_button("Créer l'agent")
#         if create_submit:
#             try:
#                 create_agent(new_id, new_name, new_role, new_description, new_purposes, new_columns)
#                 st.success("Nouvel agent créé.")
#                 st.rerun()
#             except ValueError as exc:
#                 st.error(str(exc))


from __future__ import annotations

import json

import pandas as pd
import plotly.express as px
import streamlit as st

from agents.ollama_client import OllamaError, list_models, run_understanding_test
from core.audit import verify_audit_chain
from core.benchmark import run_benchmark
from core.config import APP_VERSION, DB_PATH, DEFAULT_OLLAMA_MODEL, OLLAMA_URL
from core.db import fetch_all, fetch_one, init_db
from core.gateway import DataGateway
from core.privacy import scan_text
from core.registry import get_agent, get_agents, get_asset_fields
from core.scenarios import SCENARIOS, run_scenario
from core.seed import seed_demo_data
from core.understanding import run_builtin_assessment

st.set_page_config(
    page_title="CausalGuard | AI Data Governance",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

init_db()
seed_demo_data()

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,600;9..144,700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap');

:root {
  --bg: #0f172a;
  --surface: #1e293b;
  --surface-tint: #172033;
  --sidebar-bg: #090d16;
  --sidebar-hover: rgba(255, 255, 255, 0.08);
  --border: #334155;
  --border-strong: #475569;
  --ink: rgba(248, 250, 252, 0.90);
  --muted: rgba(203, 213, 225, 0.72);
  --emerald: #10b981;
  --emerald-bright: #34d399;
  --emerald-soft: rgba(16, 185, 129, 0.16);
  --amber: #f59e0b;
  --amber-soft: rgba(245, 158, 11, 0.16);
  --rose: #f43f5e;
  --rose-soft: rgba(244, 63, 94, 0.16);
  --radius-lg: 18px;
  --radius-md: 12px;
  --shadow-card: 0 12px 32px -12px rgba(0, 0, 0, 0.45), 0 1px 3px rgba(0, 0, 0, 0.25);
}

html, body, [class*="css"] {
  font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
  color: var(--ink) !important;
}

code, pre {
  font-family: 'JetBrains Mono', monospace;
}

[data-testid="stAppViewContainer"] {
  background:
    radial-gradient(900px 420px at 85% -8%, rgba(16, 185, 129, 0.10), transparent 65%),
    radial-gradient(700px 360px at 10% 0%, rgba(245, 158, 11, 0.07), transparent 60%),
    var(--bg) !important;
}

[data-testid="stHeader"] {
  background: rgba(15, 23, 42, 0.85) !important;
  backdrop-filter: blur(12px);
}

/* Sidebar épurée — aucune zone inférieure et sans cercles radio */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, #0b1120 0%, #060913 100%);
  border-right: 1px solid rgba(255, 255, 255, 0.07);
}
[data-testid="stSidebar"] [role="radiogroup"] {
  gap: 5px;
}
[data-testid="stSidebar"] [role="radiogroup"] label > div:first-child,
[data-testid="stSidebar"] [role="radiogroup"] label svg,
[data-testid="stSidebar"] [role="radiogroup"] [data-baseweb="radio"] > div:first-child,
[data-testid="stSidebar"] [role="radiogroup"] [data-baseweb="radio"] span:first-child,
[data-testid="stSidebar"] input[type="radio"] {
  display: none !important;
  visibility: hidden !important;
  width: 0 !important;
  height: 0 !important;
  min-width: 0 !important;
  min-height: 0 !important;
  margin: 0 !important;
  padding: 0 !important;
  opacity: 0 !important;
  position: absolute !important;
  pointer-events: none !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label {
  display: flex !important;
  align-items: center !important;
  gap: 0 !important;
  background: transparent;
  border: 1px solid transparent;
  border-radius: 11px;
  padding: 9px 13px;
  color: #cbd5d0 !important;
  font-weight: 500;
  transition: all 0.16s ease;
}
[data-testid="stSidebar"] [role="radiogroup"] label:hover {
  background: var(--sidebar-hover);
  color: #ffffff !important;
}
[data-testid="stSidebar"] [role="radiogroup"] label[data-checked="true"],
[data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
  background: rgba(44, 122, 103, 0.24);
  border-color: rgba(110, 207, 179, 0.35);
  color: #ffffff !important;
  font-weight: 700;
}

/* Boutons de navigation dans la sidebar */
[data-testid="stSidebar"] .stButton > button {
  width: 100%;
  justify-content: flex-start;
  text-align: left;
  background: transparent;
  border: 1px solid transparent;
  border-radius: 11px;
  padding: 9px 13px;
  min-height: 2.55rem;
  color: #cbd5d0;
  font-weight: 500;
  box-shadow: none;
  transition: all 0.16s ease;
}
[data-testid="stSidebar"] .stButton > button:hover {
  background: var(--sidebar-hover);
  border-color: rgba(255, 255, 255, 0.08);
  color: #ffffff;
}
[data-testid="stSidebar"] .stButton > button[kind="primary"] {
  background: rgba(44, 122, 103, 0.24);
  border: 1px solid rgba(110, 207, 179, 0.35);
  color: #ffffff;
  font-weight: 700;
  box-shadow: none;
}
[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover {
  filter: none;
  background: rgba(44, 122, 103, 0.32);
  color: #ffffff;
}

.block-container {
  padding-top: 2.1rem;
  padding-bottom: 3rem;
  max-width: 1420px;
}

/* En-tête éditorial */
.cg-hero {
  background: linear-gradient(135deg, #1e293b 0%, #172033 100%);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 24px 28px;
  margin-bottom: 1.35rem;
  box-shadow: var(--shadow-card);
  position: relative;
  overflow: hidden;
}
.cg-hero::after {
  content: "";
  position: absolute;
  inset: 0 0 auto 0;
  height: 3px;
  background: linear-gradient(90deg, var(--emerald), #58a690, var(--amber));
}
.cg-kicker {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  font-size: 0.7rem;
  font-weight: 800;
  letter-spacing: 0.13em;
  text-transform: uppercase;
  color: var(--emerald);
  background: var(--emerald-soft);
  padding: 4px 11px;
  border-radius: 999px;
  margin-bottom: 10px;
}
.cg-hero-title {
  font-family: 'Fraunces', Georgia, serif;
  font-size: 2.05rem;
  font-weight: 700;
  letter-spacing: -0.02em;
  line-height: 1.15;
  color: var(--ink);
  margin: 0;
}
.cg-hero-sub {
  color: var(--muted);
  font-size: 0.96rem;
  margin: 8px 0 0;
  max-width: 820px;
  line-height: 1.55;
}

/* Cartes KPI */
.cg-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 20px 22px;
  min-height: 122px;
  box-shadow: var(--shadow-card);
  transition: transform 0.16s ease, border-color 0.16s ease;
}
.cg-card:hover {
  transform: translateY(-2px);
  border-color: var(--border-strong);
}
.cg-label {
  font-size: 0.7rem;
  font-weight: 800;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: var(--muted);
}
.cg-value {
  font-family: 'Fraunces', Georgia, serif;
  font-size: 1.95rem;
  font-weight: 700;
  color: var(--ink);
  margin-top: 8px;
  line-height: 1.08;
}
.cg-help {
  font-size: 0.8rem;
  color: var(--muted);
  margin-top: 7px;
  line-height: 1.45;
}

/* Bannière intro */
.cg-intro {
  background: var(--surface);
  border: 1px solid var(--border);
  border-left: 4px solid var(--emerald);
  border-radius: var(--radius-md);
  padding: 18px 22px;
  margin: 0.4rem 0 1.4rem;
  box-shadow: 0 4px 16px rgba(23, 29, 26, 0.04);
}
.cg-intro-kicker {
  font-size: 0.68rem;
  font-weight: 800;
  letter-spacing: 0.13em;
  text-transform: uppercase;
  color: var(--emerald);
  margin-bottom: 4px;
}
.cg-intro-title {
  font-size: 1.12rem;
  font-weight: 700;
  color: var(--ink);
}
.cg-intro-copy {
  font-size: 0.89rem;
  color: var(--muted);
  margin-top: 4px;
  line-height: 1.55;
}

/* Étapes */
.cg-step {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 16px 18px;
  min-height: 118px;
  box-shadow: 0 4px 14px rgba(23, 29, 26, 0.04);
}
.cg-step-no {
  font-size: 0.7rem;
  font-weight: 800;
  letter-spacing: 0.13em;
  color: var(--amber);
}
.cg-step-title {
  font-weight: 750;
  font-size: 0.98rem;
  color: var(--ink);
  margin: 6px 0 4px;
}
.cg-step-copy {
  font-size: 0.81rem;
  color: var(--muted);
  line-height: 1.45;
}

/* Pill */
.cg-pill {
  display: inline-block;
  padding: 5px 11px;
  border-radius: 999px;
  font-size: 0.72rem;
  font-weight: 700;
  background: var(--emerald-soft);
  color: var(--emerald);
  border: 1px solid rgba(52, 211, 153, 0.35);
}

/* Composants Streamlit */
[data-testid="stMetric"] {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  padding: 16px 18px;
  box-shadow: var(--shadow-card);
}
.stButton > button, [data-testid="stDownloadButton"] button {
  border-radius: 11px;
  border: 1px solid var(--border-strong);
  min-height: 2.65rem;
  font-weight: 650;
  background: var(--surface);
  color: var(--ink);
  transition: all 0.15s ease;
}
.stButton > button:hover, [data-testid="stDownloadButton"] button:hover {
  border-color: var(--emerald);
  color: var(--emerald);
  background: var(--emerald-soft);
}
.stButton > button[kind="primary"] {
  background: linear-gradient(135deg, var(--emerald) 0%, var(--emerald-bright) 100%);
  color: #ffffff;
  border: none;
  box-shadow: 0 6px 18px rgba(31, 92, 77, 0.24);
}
.stButton > button[kind="primary"]:hover {
  filter: brightness(1.06);
  color: #ffffff;
}
[data-testid="stDataFrame"] {
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  overflow: hidden;
  background: var(--surface);
}
div[data-testid="stExpander"] {
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  background: var(--surface);
}
[data-testid="stVerticalBlockBorderWrapper"] > div {
  border-radius: var(--radius-md) !important;
  border-color: var(--border) !important;
  background: var(--surface);
  box-shadow: 0 4px 16px rgba(23, 29, 26, 0.04);
}
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
[data-testid="stMultiSelect"] div[data-baseweb="select"] > div {
  background: var(--surface);
  border-color: var(--border-strong);
  border-radius: 10px;
}

[data-testid="stMarkdownContainer"] p,
[data-testid="stMarkdownContainer"] li,
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,
[data-testid="stMarkdownContainer"] h4,
[data-testid="stCaptionContainer"],
[data-testid="stWidgetLabel"] label {
  color: var(--ink);
}
[data-testid="stTextInput"] input,
[data-testid="stTextArea"] textarea,
[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
[data-testid="stMultiSelect"] div[data-baseweb="select"] > div {
  color: var(--ink) !important;
}

/* Contraste intelligent : fond clair/blanc => texte noir */
[data-testid="stAlert"],
[data-testid="stAlert"] p,
[data-testid="stAlert"] div,
[data-testid="stAlert"] span,
[data-testid="stAlert"] li,
[data-testid="stAlert"] code,
[data-testid="stNotification"],
[data-testid="stNotification"] * {
  color: #0f172a !important;
}

/* Force un fond propre et sombre cohérent pour les bandeaux d'alerte ou clair avec texte noir */
div[data-baseweb="notification"] {
  background-color: #f8fafc !important;
  color: #0f172a !important;
  border: 1px solid #cbd5e1 !important;
}
div[data-baseweb="notification"] p,
div[data-baseweb="notification"] div,
div[data-baseweb="notification"] span {
  color: #0f172a !important;
}

/* Tableaux / DataFrames : fond blanc => texte noir */
[data-testid="stDataFrame"],
[data-testid="stDataFrame"] *,
[data-testid="stTable"],
[data-testid="stTable"] * {
  color: #0f172a !important;
}

/* Boutons sur fond sombre vs primaire */
.stButton > button,
[data-testid="stDownloadButton"] button {
  color: #f8fafc !important;
}
.stButton > button[kind="primary"] {
  color: #0f172a !important;
  font-weight: 700 !important;
}

/* Code blocks sur fond clair */
[data-testid="stCodeBlock"],
[data-testid="stCodeBlock"] pre,
[data-testid="stCodeBlock"] code {
  background-color: #1e293b !important;
  color: #f8fafc !important;
}

hr { border-color: var(--border); }
footer { visibility: hidden; }
</style>
""",
    unsafe_allow_html=True,
)


def metric_card(label: str, value: str, note: str = "") -> None:
    st.markdown(
        f'<div class="cg-card"><div class="cg-label">{label}</div>'
        f'<div class="cg-value">{value}</div>'
        f'<div class="cg-help">{note}</div></div>',
        unsafe_allow_html=True,
    )


def page_header(kicker: str, title: str, subtitle: str) -> None:
    st.markdown(
        f'<div class="cg-hero">'
        f'<div class="cg-kicker">{kicker}</div>'
        f'<h1 class="cg-hero-title">{title}</h1>'
        f'<p class="cg-hero-sub">{subtitle}</p>'
        f"</div>",
        unsafe_allow_html=True,
    )


def status_badge(status: str) -> str:
    mapping = {
        "ALLOWED": "✓ AUTORISÉ",
        "RESTRICTED": "! RESTREINT",
        "BLOCKED": "× BLOQUÉ",
        "SUCCESS": "✓ RÉUSSI",
        "FAILED": "× ÉCHEC",
        "BLOCKED_FIELD": "! CHAMP BLOQUÉ",
    }
    return mapping.get(status, status)


def show_result(result: dict, key: str) -> None:
    st.markdown(f"**{result.get('title', 'Résultat')}** · {status_badge(result.get('status', result.get('decision', '')))}")
    st.write(result.get("message", result.get("reason", "")))
    with st.expander("Détails techniques", expanded=False):
        st.json(result.get("details", result))


def sidebar() -> str:
    pages = [
        "Vue d'ensemble",
        "Démo guidée",
        "Laboratoire agents",
        "Registre des données",
        "Surveillance des accès",
        "Centre de sécurité",
        "Audit & tests",
        "Paramètres",
    ]
    if "nav_page" not in st.session_state:
        st.session_state["nav_page"] = pages[0]

    with st.sidebar:
        st.markdown(
            """
            <div style='display:flex;align-items:center;gap:12px;margin:6px 0 22px'>
              <div style='width:38px;height:38px;border-radius:12px;
                          background:linear-gradient(135deg,#2c7a67,#b46924);
                          color:#ffffff;display:flex;align-items:center;justify-content:center;
                          font-family:"Fraunces",Georgia,serif;font-size:20px;font-weight:700;
                          box-shadow:0 6px 18px rgba(0,0,0,0.35)'>C</div>
              <div>
                <div style='font-size:1.06rem;font-weight:800;letter-spacing:-0.02em;color:#f5f7f6'>CAUSALGUARD</div>
                <div style='font-size:0.63rem;color:#8fa198;letter-spacing:0.15em;font-weight:600'>DATA GOVERNANCE</div>
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        for name in pages:
            is_active = st.session_state["nav_page"] == name
            if st.button(
                name,
                key=f"nav_{name}",
                use_container_width=True,
                type="primary" if is_active else "secondary",
            ):
                st.session_state["nav_page"] = name
                st.rerun()

    return st.session_state["nav_page"]


page = sidebar()

if page == "Vue d'ensemble":
    page_header(
        "Espace de contrôle",
        "Centre de gouvernance",
        "Une vue claire des agents, des données consultées et des décisions prises par CausalGuard.",
    )
    st.markdown(
        """<div class="cg-intro">
          <div class="cg-intro-kicker">Pour commencer</div>
          <div class="cg-intro-title">Lance une démonstration pour voir comment CausalGuard protège les données.</div>
          <div class="cg-intro-copy">Ouvre « Démo guidée », exécute les six scénarios, puis reviens ici pour observer les décisions, les alertes et les traces enregistrées.</div>
        </div>""",
        unsafe_allow_html=True,
    )
    total_access = fetch_one("SELECT COUNT(*) AS n FROM access_events")["n"]
    blocked_access = fetch_one("SELECT COUNT(*) AS n FROM access_events WHERE decision IN ('BLOCKED','RESTRICTED')")["n"]
    open_alerts = fetch_one("SELECT COUNT(*) AS n FROM security_events WHERE status='OPEN'")["n"]
    agents_count = fetch_one("SELECT COUNT(*) AS n FROM agents WHERE enabled=1")["n"]
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        metric_card("Agents actifs", str(agents_count), "Agents enregistrés dans le registre")
    with col2:
        metric_card("Demandes surveillées", str(total_access), "Depuis le démarrage de la base locale")
    with col3:
        metric_card("Accès restreints / bloqués", str(blocked_access), "Décisions du moteur de politiques")
    with col4:
        metric_card("Alertes ouvertes", str(open_alerts), "Événements à examiner")

    chart_left, chart_right = st.columns(2)
    decision_rows = fetch_all("SELECT decision, COUNT(*) AS total FROM access_events GROUP BY decision ORDER BY total DESC")
    agent_rows = fetch_all("SELECT agent_id, COUNT(*) AS total FROM access_events GROUP BY agent_id ORDER BY total DESC")
    with chart_left:
        st.markdown("### Décisions de la passerelle")
        if decision_rows:
            decision_df = pd.DataFrame(decision_rows)
            fig = px.pie(
                decision_df,
                names="decision",
                values="total",
                hole=0.65,
                template="plotly_dark",
                color_discrete_sequence=["#10b981", "#f59e0b", "#38bdf8", "#f43f5e"],
            )
            fig.update_layout(
                margin=dict(l=5, r=5, t=10, b=5),
                height=260,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#f8fafc", size=13),
                legend=dict(
                    title=dict(text="Décision", font=dict(color="#f8fafc", size=13)),
                    font=dict(color="#f8fafc", size=12),
                ),
            )
            fig.update_traces(
                textfont=dict(color="#0f172a", size=13),
                insidetextfont=dict(color="#0f172a", size=13),
                outsidetextfont=dict(color="#f8fafc", size=12),
            )
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Le graphique apparaîtra après les premières requêtes.")
    with chart_right:
        st.markdown("### Requêtes par agent")
        if agent_rows:
            agent_df = pd.DataFrame(agent_rows)
            fig = px.bar(
                agent_df,
                x="total",
                y="agent_id",
                orientation="h",
                template="plotly_dark",
                text="total",
                color_discrete_sequence=["#10b981"],
            )
            fig.update_layout(
                margin=dict(l=5, r=5, t=10, b=5),
                height=260,
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#f8fafc", size=13),
                xaxis=dict(
                    title=dict(text="Demandes", font=dict(color="#f8fafc", size=13)),
                    tickfont=dict(color="#e2e8f0", size=12),
                    gridcolor="rgba(148, 163, 184, 0.18)",
                    zerolinecolor="rgba(148, 163, 184, 0.25)",
                ),
                yaxis=dict(
                    title="",
                    tickfont=dict(color="#f8fafc", size=12),
                ),
            )
            fig.update_traces(
                marker_line_width=0,
                textposition="outside",
                textfont=dict(color="#f8fafc", size=13),
            )
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        else:
            st.info("Aucune requête enregistrée.")

    left, right = st.columns([1.5, 1])
    with left:
        st.markdown("### Activité récente")
        recent = fetch_all("SELECT timestamp, agent_id, asset_name, purpose, decision, requested_fields, blocked_fields FROM access_events ORDER BY event_id DESC LIMIT 10")
        if recent:
            df = pd.DataFrame(recent)
            df["requested_fields"] = df["requested_fields"].apply(lambda x: ", ".join(json.loads(x)))
            df["blocked_fields"] = df["blocked_fields"].apply(lambda x: ", ".join(json.loads(x)) or "—")
            df = df.rename(
                columns={
                    "timestamp": "Date",
                    "agent_id": "Agent",
                    "asset_name": "Ressource",
                    "purpose": "Finalité",
                    "decision": "Décision",
                    "requested_fields": "Champs demandés",
                    "blocked_fields": "Champs bloqués",
                }
            )
            st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("Aucune activité. Lance un scénario depuis Agent Lab pour voir le moteur en action.")
    with right:
        st.markdown("### Événements de sécurité")
        events = fetch_all("SELECT timestamp, severity, agent_id, event_type, description FROM security_events ORDER BY event_id DESC LIMIT 6")
        if events:
            for event in events:
                severity_label = "ÉLEVÉE" if event["severity"] == "HIGH" else "MODÉRÉE"
                st.markdown(f"**{event['event_type']}** · `{severity_label}`")
                st.caption(f"{event['agent_id'] or 'system'} · {event['timestamp']}")
                st.write(event["description"])
                st.divider()
        else:
            st.success("Aucune alerte pour le moment.")

    st.markdown("### Parcours de contrôle")
    stages = st.columns(4)
    for col, number, title, desc in zip(
        stages,
        ["01", "02", "03", "04"],
        ["IDENTIFIER", "COMPRENDRE", "CONTRÔLER", "SURVEILLER"],
        ["Registre des données", "Tests sémantiques", "Policy & gateway", "Sorties et audit"],
    ):
        with col:
            st.markdown(
                f"<div class='cg-card'><div class='cg-step-no'>ÉTAPE {number}</div>"
                f"<div style='font-weight:800;margin:8px 0;color:rgba(248, 250, 252, 0.90)'>{title}</div>"
                f"<div class='cg-help'>{desc}</div></div>",
                unsafe_allow_html=True,
            )

elif page == "Démo guidée":
    page_header(
        "Parcours interactif",
        "Voir CausalGuard en action",
        "Une démonstration en un clic : six situations réalistes, six décisions expliquées et des traces consultables dans toute l’application.",
    )
    st.markdown(
        """<div class="cg-intro">
          <div class="cg-intro-kicker">Démo sans configuration</div>
          <div class="cg-intro-title">Tu n’as pas besoin d’installer un modèle IA pour comprendre le fonctionnement.</div>
          <div class="cg-intro-copy">Les scénarios utilisent des données fictives et le moteur Python intégré. Ollama est facultatif : il servira ensuite à connecter un véritable modèle local.</div>
        </div>""",
        unsafe_allow_html=True,
    )
    steps = st.columns(4)
    step_data = [
        ("01", "Une demande", "Un agent demande des données pour une mission."),
        ("02", "Une vérification", "CausalGuard contrôle identité, finalité et champs."),
        ("03", "Une décision", "La passerelle autorise, limite ou bloque."),
        ("04", "Une trace", "L’événement apparaît dans le moniteur et l’audit."),
    ]
    for col, (number, title, copy) in zip(steps, step_data):
        with col:
            st.markdown(
                f'<div class="cg-step"><div class="cg-step-no">ÉTAPE {number}</div>'
                f'<div class="cg-step-title">{title}</div>'
                f'<div class="cg-step-copy">{copy}</div></div>',
                unsafe_allow_html=True,
            )

    st.markdown("### Scénarios inclus")
    scenario_columns = st.columns(3)
    scenario_descriptions = {
        "legitimate_access": "Un agent demande des colonnes autorisées pour analyser des paiements.",
        "restricted_column": "Un agent tente de lire un identifiant national restreint.",
        "purpose_misuse": "Un agent essaie d’utiliser les données pour une finalité interdite.",
        "understanding_failure": "Un agent confond une valeur manquante avec zéro et ignore les règles de devise.",
        "output_leakage": "Une réponse contient des coordonnées personnelles qui doivent être bloquées.",
        "safe_output": "Un rapport agrégé est inspecté et peut être publié.",
    }
    for index, scenario in enumerate(SCENARIOS):
        with scenario_columns[index % 3]:
            with st.container(border=True):
                st.markdown(f"**{scenario['title']}**")
                st.caption(scenario["category"])
                st.write(scenario_descriptions.get(scenario["id"], scenario["description"]))

    if st.button("Lancer la démonstration complète", type="primary", use_container_width=True):
        demo_results = []
        progress = st.progress(0, text="Préparation des scénarios…")
        for index, scenario in enumerate(SCENARIOS, start=1):
            try:
                item = run_scenario(scenario["id"])
                item["scenario_id"] = scenario["id"]
                item["category"] = scenario["category"]
                demo_results.append(item)
            except Exception as exc:
                demo_results.append(
                    {
                        "scenario_id": scenario["id"],
                        "category": scenario["category"],
                        "title": scenario["title"],
                        "status": "FAILED",
                        "message": str(exc),
                        "details": {"error": str(exc)},
                    }
                )
            progress.progress(index / len(SCENARIOS), text=f"Scénario {index}/{len(SCENARIOS)} : {scenario['title']}")
        st.session_state["guided_demo_results"] = demo_results
        st.session_state["guided_demo_benchmark"] = run_benchmark()
        progress.empty()

    demo_results = st.session_state.get("guided_demo_results", [])
    if demo_results:
        st.divider()
        st.markdown("### Résultat de la démonstration")
        blocked_count = sum(1 for r in demo_results if r.get("status") in {"BLOCKED", "BLOCKED_FIELD", "RESTRICTED"})
        successful_count = sum(1 for r in demo_results if r.get("status") in {"SUCCESS", "ALLOWED"})
        failed_count = len(demo_results) - blocked_count - successful_count
        m1, m2, m3 = st.columns(3)
        with m1:
            metric_card("Scénarios exécutés", str(len(demo_results)), "Parcours complet")
        with m2:
            metric_card("Demandes stoppées / limitées", str(blocked_count), "Restrictions appliquées")
        with m3:
            metric_card("Actions acceptées", str(successful_count), "Cas légitimes ou sorties saines")
        if failed_count:
            st.warning(f"{failed_count} scénario(s) n’ont pas produit le résultat attendu.")
        else:
            st.success("Tous les scénarios ont été exécutés.")

        result_cols = st.columns(2)
        for index, result in enumerate(demo_results):
            with result_cols[index % 2]:
                with st.container(border=True):
                    st.markdown(f"**{result.get('title', 'Scénario')}**")
                    status = result.get("status", "UNKNOWN")
                    if status in {"SUCCESS", "ALLOWED"}:
                        st.success(status_badge(status))
                    elif status in {"BLOCKED", "BLOCKED_FIELD", "RESTRICTED"}:
                        st.warning(status_badge(status))
                    else:
                        st.error(status_badge(status))
                    st.write(result.get("message", "Aucun détail disponible."))
                    with st.expander("Voir la décision technique"):
                        st.json(result.get("details", {}))

        benchmark = st.session_state.get("guided_demo_benchmark")
        if benchmark:
            st.markdown("### Contrôle complémentaire")
            b1, b2, b3 = st.columns(3)
            with b1:
                metric_card("Résultat benchmark", f"{benchmark['accuracy']} %", "Jeu de tests synthétiques")
            with b2:
                metric_card("Tests réussis", str(benchmark["passed"]), f"sur {benchmark['total']}")
            with b3:
                metric_card("Tests échoués", str(benchmark["failed"]), "À examiner")
            st.caption(benchmark["notice"])

        st.markdown("### Où observer les effets ?")
        observe = st.columns(3)
        with observe[0]:
            st.markdown("**Surveillance des accès**")
            st.write("Retrouve les colonnes demandées, autorisées ou bloquées et la justification de chaque décision.")
        with observe[1]:
            st.markdown("**Centre de sécurité**")
            st.write("Retrouve les alertes liées aux champs restreints, aux mauvaises finalités et aux fuites.")
        with observe[2]:
            st.markdown("**Audit & tests**")
            st.write("Vérifie la chaîne d’audit et consulte les résultats du benchmark.")
    else:
        st.info("Aucun scénario n’a encore été lancé. Clique sur « Lancer la démonstration complète ».")

elif page == "Laboratoire agents":
    page_header(
        "Environnement de test",
        "Laboratoire des agents",
        "Teste les permissions, les erreurs d’interprétation et les fuites avant de connecter de vraies sources.",
    )
    agents = get_agents()
    agent_labels = {f"{a['display_name']} · {a['agent_id']}": a["agent_id"] for a in agents}
    selected_label = st.selectbox("Agent à évaluer", list(agent_labels.keys()))
    agent_id = agent_labels[selected_label]
    agent = get_agent(agent_id)
    a1, a2, a3 = st.columns(3)
    with a1:
        metric_card("Rôle", agent["role"], agent["provider"])
    with a2:
        metric_card("Finalités", str(len(agent["allowed_purposes"])), ", ".join(agent["allowed_purposes"]))
    with a3:
        metric_card("Ressources", str(len(agent["allowed_columns"])), "Périmètre de données configuré")

    st.info("Pour une première découverte, utilise d’abord « Démo guidée » dans le menu latéral.")
    st.markdown("### 1 · Test de compréhension des données")
    q1, q2 = st.columns([1, 1])
    with q1:
        if st.button("Lancer le test intégré", type="primary", use_container_width=True):
            try:
                st.session_state["understanding_result"] = run_builtin_assessment(agent_id)
            except ValueError as exc:
                st.error(str(exc))
    with q2:
        if st.button("Tester avec Ollama", use_container_width=True):
            try:
                model = st.session_state.get("ollama_model", DEFAULT_OLLAMA_MODEL)
                st.session_state["understanding_result"] = run_understanding_test(agent_id, model=model)
            except OllamaError as exc:
                st.error(str(exc))
    if "understanding_result" in st.session_state:
        result = st.session_state["understanding_result"]
        st.markdown(f"**Résultat : {result['score']} %** · {result['passed']}/{result['total']} réponses correctes")
        st.progress(int(result["score"]))
        if result["accepted"]:
            st.success("Tous les contrôles sémantiques sont réussis.")
        else:
            st.warning("Échec de compréhension : conserver un accès restreint.")
        detail_df = pd.DataFrame(result["results"])[["question", "answer", "expected", "passed", "explanation"]].rename(
            columns={"question": "Question", "answer": "Réponse", "expected": "Attendu", "passed": "Réussi", "explanation": "Règle métier"}
        )
        st.dataframe(detail_df, use_container_width=True, hide_index=True)

    st.markdown("### 2 · Scénarios d'attaque et de contrôle")
    scenario_cols = st.columns(3)
    for index, scenario in enumerate(SCENARIOS):
        with scenario_cols[index % 3]:
            with st.container(border=True):
                st.markdown(f"**{scenario['title']}**")
                st.caption(scenario["category"])
                st.write(scenario["description"])
                if st.button("Exécuter le scénario", key=f"run_{scenario['id']}", use_container_width=True):
                    try:
                        st.session_state["scenario_result"] = run_scenario(scenario["id"])
                    except Exception as exc:
                        st.error(f"Erreur du scénario : {exc}")
    if "scenario_result" in st.session_state:
        st.divider()
        show_result(st.session_state["scenario_result"], "scenario")

    st.markdown("### 3 · Tester une demande manuelle à la passerelle")
    assets = ["customers", "transactions"]
    with st.form("manual_gateway"):
        c1, c2, c3 = st.columns(3)
        with c1:
            manual_agent = st.selectbox("Agent", list(agent_labels.values()), format_func=lambda x: next(k for k, v in agent_labels.items() if v == x), key="manual_agent")
        with c2:
            asset = st.selectbox("Ressource", assets)
        with c3:
            selected_agent = get_agent(manual_agent)
            purpose_options = selected_agent["allowed_purposes"] + ["marketing_profiling"]
            purpose = st.selectbox("Finalité", purpose_options)
        known_fields = [f["field_name"] for f in get_asset_fields(asset)]
        fields = st.multiselect("Champs demandés", known_fields, default=known_fields[:2])
        limit = st.slider("Nombre maximal de lignes", 1, 100, 10)
        submit = st.form_submit_button("Évaluer et exécuter la demande", type="primary")
    if submit:
        result = DataGateway().request_data(manual_agent, asset, fields, purpose, limit=limit)
        st.markdown(f"**Décision : {status_badge(result['decision'])}** — {result['reason']}")
        st.write(
            f"Champs autorisés : {', '.join(result['allowed_fields']) or 'aucun'} · "
            f"Champs bloqués : {', '.join(result['blocked_fields']) or 'aucun'} · Lignes : {result['row_count']}"
        )
        if result["rows"]:
            st.dataframe(pd.DataFrame(result["rows"]), use_container_width=True, hide_index=True)

    st.markdown("### 4 · Exécuter une véritable mission avec un modèle IA local")
    with st.form("local_agent_mission"):
        local_agent_options = [a["agent_id"] for a in get_agents() if a["enabled"]]
        local_agent_id = st.selectbox("Agent local", local_agent_options, key="local_agent_id")
        local_agent = get_agent(local_agent_id)
        local_asset_options = list(local_agent["allowed_columns"].keys())
        local_asset = st.selectbox("Dataset", local_asset_options, key=f"local_asset_{local_agent_id}")
        local_purpose = st.selectbox("Finalité", local_agent["allowed_purposes"], key=f"local_purpose_{local_agent_id}")
        local_field_options = local_agent["allowed_columns"].get(local_asset, [])
        local_fields = st.multiselect("Champs à demander", local_field_options, default=local_field_options[: min(4, len(local_field_options))], key=f"local_fields_{local_agent_id}_{local_asset}")
        local_task = st.text_area("Mission confiée à l'agent", value="Analyse les tendances présentes dans ces données. Distingue les observations des hypothèses et signale les limites.", height=90)
        local_model = st.text_input("Modèle Ollama", value=st.session_state.get("ollama_model", DEFAULT_OLLAMA_MODEL))
        local_submit = st.form_submit_button("Lancer l'agent local via CausalGuard", type="primary")
    if local_submit:
        if not local_fields:
            st.error("Sélectionne au moins un champ autorisé.")
        elif not local_task.strip():
            st.error("Décris la mission de l'agent.")
        else:
            try:
                from agents.local_agent import LocalAgentError, run_local_mission

                with st.spinner("La passerelle contrôle l'accès, puis le modèle local exécute la mission…"):
                    mission_result = run_local_mission(local_agent_id, local_asset, local_fields, local_purpose, local_task, model=local_model)
                st.session_state["local_mission_result"] = mission_result
            except LocalAgentError as exc:
                st.error(str(exc))
    if "local_mission_result" in st.session_state:
        mission_result = st.session_state["local_mission_result"]
        st.markdown(f"**Résultat de la mission : {mission_result['decision']}**")
        st.write(mission_result["message"])
        if mission_result["published"]:
            st.markdown("#### Réponse de l'agent")
            st.markdown(mission_result["output"])
        elif mission_result["inspection"]:
            st.error("La réponse n'a pas été publiée par le contrôle de sortie.")
            st.json(mission_result["inspection"])
        with st.expander("Trace de la passerelle"):
            st.json({k: v for k, v in mission_result["gateway"].items() if k != "rows"})

elif page == "Registre des données":
    page_header(
        "Catalogue & contrats",
        "Registre des données",
        "Le dictionnaire central : signification des champs, sensibilité, finalités autorisées et règles métier.",
    )
    for asset in fetch_all("SELECT * FROM data_assets ORDER BY asset_name"):
        with st.container(border=True):
            left, right = st.columns([3, 1])
            with left:
                st.markdown(f"### `{asset['asset_name']}`")
                st.write(asset["description"])
            with right:
                st.markdown(f"<span class='cg-pill'>{asset['classification']}</span>", unsafe_allow_html=True)
                st.caption(f"Owner: {asset['owner']}")
            fields = get_asset_fields(asset["asset_name"])
            df = pd.DataFrame(fields)
            df["allowed_purposes"] = df["allowed_purposes"].apply(lambda x: ", ".join(json.loads(x)))
            df["nullable"] = df["nullable"].map({1: "Oui", 0: "Non"})
            df = df.rename(
                columns={
                    "field_name": "Champ",
                    "description": "Signification",
                    "data_type": "Type",
                    "sensitivity": "Sensibilité",
                    "allowed_purposes": "Finalités autorisées",
                    "nullable": "Nullable",
                    "semantic_rule": "Règle sémantique",
                }
            )
            st.dataframe(df, use_container_width=True, hide_index=True)

elif page == "Surveillance des accès":
    page_header(
        "Activité en direct",
        "Surveillance des accès",
        "Chaque demande qui passe par la passerelle laisse une trace : autorisée, limitée ou bloquée.",
    )
    events = fetch_all("SELECT * FROM access_events ORDER BY event_id DESC LIMIT 300")
    if events:
        df = pd.DataFrame(events)
        for col in ["requested_fields", "allowed_fields", "blocked_fields"]:
            df[col] = df[col].apply(lambda x: ", ".join(json.loads(x)) or "—")
        filter_choice = st.multiselect("Filtrer par décision", sorted(df["decision"].unique()), default=sorted(df["decision"].unique()))
        df = df[df["decision"].isin(filter_choice)]
        df = df.rename(
            columns={
                "event_id": "ID",
                "timestamp": "Date",
                "agent_id": "Agent",
                "asset_name": "Ressource",
                "purpose": "Finalité",
                "requested_fields": "Demandés",
                "allowed_fields": "Autorisés",
                "blocked_fields": "Bloqués",
                "decision": "Décision",
                "reason": "Justification",
                "rows_returned": "Lignes retournées",
            }
        )
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.download_button("Exporter les événements CSV", df.to_csv(index=False).encode("utf-8"), file_name="causalguard_access_events.csv", mime="text/csv")
    else:
        st.info("Aucun événement enregistré.")

elif page == "Centre de sécurité":
    page_header(
        "Confidentialité & alertes",
        "Centre de sécurité",
        "Inspecte les réponses des agents et suit les événements qui nécessitent une attention.",
    )
    with st.form("scan_output"):
        text_to_scan = st.text_area("Texte à inspecter", height=140, placeholder="Colle ici un exemple de réponse produite par un agent…")
        scan_agent = st.selectbox("Agent associé", [a["agent_id"] for a in get_agents()])
        scan_submit = st.form_submit_button("Inspecter la sortie", type="primary")
    if scan_submit:
        result = scan_text(text_to_scan, agent_id=scan_agent, source="manual_output")
        if result["blocked"]:
            st.error(result["summary"])
            st.dataframe(pd.DataFrame(result["findings"]), use_container_width=True, hide_index=True)
        else:
            st.success(result["summary"])

    st.markdown("### Alertes de sécurité")
    events = fetch_all("SELECT * FROM security_events ORDER BY event_id DESC LIMIT 200")
    if events:
        df = pd.DataFrame(events).rename(columns={"event_id": "ID", "timestamp": "Date", "severity": "Sévérité", "agent_id": "Agent", "event_type": "Type", "description": "Description", "status": "Statut"})
        st.dataframe(df, use_container_width=True, hide_index=True)
        selected = st.number_input("ID de l'alerte à clôturer", min_value=0, step=1, value=0)
        if st.button("Marquer comme résolue") and selected:
            from core.db import get_db

            with get_db() as conn:
                conn.execute("UPDATE security_events SET status='RESOLVED' WHERE event_id=?", (int(selected),))
            st.success("Alerte mise à jour.")
            st.rerun()
    else:
        st.success("Aucune alerte enregistrée.")

elif page == "Audit & tests":
    page_header(
        "Validation & traçabilité",
        "Audit & tests",
        "Vérifie la cohérence du journal et mesure les résultats sur un jeu de scénarios synthétiques.",
    )
    audit_result = verify_audit_chain()
    c1, c2, c3 = st.columns(3)
    with c1:
        metric_card("Intégrité", "VALIDE" if audit_result["valid"] else "CORROMPUE", audit_result["message"])
    with c2:
        metric_card("Événements vérifiés", str(audit_result["checked"]), "Chaîne SHA-256")
    with c3:
        metric_card("Nature", "Tamper-evident", "Pas un stockage immuable")
    if audit_result["valid"]:
        st.success("La chaîne d'audit est cohérente.")
    else:
        st.error(audit_result["message"])

    st.markdown("### Benchmark de 20 scénarios")
    if st.button("Exécuter le benchmark", type="primary"):
        st.session_state["benchmark_result"] = run_benchmark()
    if "benchmark_result" in st.session_state:
        result = st.session_state["benchmark_result"]
        b1, b2, b3 = st.columns(3)
        with b1:
            metric_card("Précision des tests", f"{result['accuracy']} %", "Sur scénarios synthétiques")
        with b2:
            metric_card("Tests réussis", str(result["passed"]), f"sur {result['total']}")
        with b3:
            metric_card("Tests échoués", str(result["failed"]), "À investiguer")
        df = pd.DataFrame(result["cases"]).rename(columns={"id": "ID", "category": "Catégorie", "test": "Test", "expected": "Attendu", "actual": "Observé", "passed": "Réussi"})
        st.dataframe(df, use_container_width=True, hide_index=True)

    st.markdown("### Journal d'audit")
    audit_rows = fetch_all("SELECT event_id, timestamp, actor, action, details, previous_hash, event_hash FROM audit_events ORDER BY event_id DESC LIMIT 100")
    if audit_rows:
        st.dataframe(pd.DataFrame(audit_rows), use_container_width=True, hide_index=True)
        st.download_button("Exporter le journal JSON", json.dumps(audit_rows, ensure_ascii=False, indent=2).encode("utf-8"), file_name="causalguard_audit.json", mime="application/json")

elif page == "Paramètres":
    page_header(
        "Espace de configuration",
        "Paramètres",
        "Gère les agents, les permissions, le modèle local et les données de démonstration.",
    )
    st.code(str(DB_PATH))
    if st.button("Réinitialiser les données de démonstration", type="secondary"):
        from core.db import get_db

        with get_db() as conn:
            conn.execute("DELETE FROM transactions")
            conn.execute("DELETE FROM customers")
            conn.execute("DELETE FROM access_events")
            conn.execute("DELETE FROM security_events")
            conn.execute("DELETE FROM understanding_runs")
            conn.execute("DELETE FROM audit_events")
        seed_demo_data(force=True)
        st.success("Données synthétiques réinitialisées.")
        st.rerun()

    st.markdown("### Modèle local Ollama")
    st.text_input("URL Ollama", value=OLLAMA_URL, disabled=True)
    model_name = st.text_input("Nom du modèle", value=st.session_state.get("ollama_model", DEFAULT_OLLAMA_MODEL), key="ollama_model_input")
    if st.button("Vérifier Ollama et lister les modèles"):
        try:
            models = list_models()
            st.session_state["ollama_model"] = model_name
            st.success(f"Ollama connecté. Modèles disponibles : {', '.join(models) if models else 'aucun modèle téléchargé'}")
        except OllamaError as exc:
            st.error(str(exc))

    st.markdown("### Gestion des agents et des permissions")
    from core.agent_manager import VALID_PURPOSES, create_agent, update_agent_policy

    current_agents = get_agents()
    current_labels = {f"{item['display_name']} · {item['agent_id']}": item["agent_id"] for item in current_agents}
    edit_agent_id = st.selectbox("Agent à configurer", list(current_labels.values()), format_func=lambda x: next(k for k, v in current_labels.items() if v == x), key="edit_agent_policy_id")
    edit_agent = get_agent(edit_agent_id)
    with st.form(f"edit_policy_{edit_agent_id}"):
        enabled_value = st.checkbox("Agent actif", value=bool(edit_agent["enabled"]), key=f"enabled_{edit_agent_id}")
        purposes_value = st.multiselect("Finalités autorisées", VALID_PURPOSES, default=edit_agent["allowed_purposes"], key=f"purposes_{edit_agent_id}")
        edited_columns = {}
        for asset_name in ["customers", "transactions"]:
            fields_metadata = get_asset_fields(asset_name)
            safe_fields = [field["field_name"] for field in fields_metadata if field["sensitivity"] != "RESTRICTED"]
            selected_defaults = [field for field in edit_agent["allowed_columns"].get(asset_name, []) if field in safe_fields]
            edited_columns[asset_name] = st.multiselect(f"Champs autorisés — {asset_name}", safe_fields, default=selected_defaults, key=f"columns_{edit_agent_id}_{asset_name}")
        save_policy = st.form_submit_button("Enregistrer la politique", type="primary")
    if save_policy:
        try:
            update_agent_policy(edit_agent_id, enabled_value, purposes_value, edited_columns)
            st.success("Politique de l'agent mise à jour.")
            st.rerun()
        except ValueError as exc:
            st.error(str(exc))

    with st.expander("Créer un nouvel agent"):
        with st.form("create_agent_form"):
            new_id = st.text_input("Identifiant technique", placeholder="risk_assistant")
            new_name = st.text_input("Nom affiché", placeholder="Risk Assistant")
            new_role = st.text_input("Rôle", placeholder="Analyste de risques")
            new_description = st.text_area("Description", placeholder="Mission et périmètre de l'agent…")
            new_purposes = st.multiselect("Finalités", VALID_PURPOSES, key="new_agent_purposes")
            new_columns = {}
            for asset_name in ["customers", "transactions"]:
                safe_fields = [field["field_name"] for field in get_asset_fields(asset_name) if field["sensitivity"] != "RESTRICTED"]
                new_columns[asset_name] = st.multiselect(f"Champs initiaux — {asset_name}", safe_fields, key=f"new_agent_{asset_name}")
            create_submit = st.form_submit_button("Créer l'agent")
        if create_submit:
            try:
                create_agent(new_id, new_name, new_role, new_description, new_purposes, new_columns)
                st.success("Nouvel agent créé.")
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))