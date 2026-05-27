import streamlit as st


def load_custom_css():
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@600;700&family=IBM+Plex+Sans:wght@400;500;600;700&display=swap');

        :root {
            --bg: #071112;
            --panel: #0d1d1f;
            --panel-soft: #12292c;
            --text: #f4f7f5;
            --muted: #aab8b5;
            --line: rgba(255,255,255,0.12);
            --accent: #68e0cf;
            --accent-2: #d7ff7a;
        }

        .stApp {
            background:
                radial-gradient(circle at top left, rgba(104, 224, 207, 0.16), transparent 35%),
                radial-gradient(circle at top right, rgba(215, 255, 122, 0.10), transparent 30%),
                linear-gradient(180deg, #071112 0%, #091516 55%, #071112 100%);
            color: var(--text);
        }

        section[data-testid="stSidebar"] {
            background: linear-gradient(180deg, #081415 0%, #102224 100%);
            border-right: 1px solid var(--line);
        }

        .brand-header {
            margin: 10px 0 24px 0;
        }

        .brand-title {
            font-family: 'Space Grotesk', 'IBM Plex Sans', ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            font-size: clamp(3.4rem, 7vw, 6.8rem);
            line-height: 0.9;
            font-weight: 700;
            letter-spacing: -0.085em;
            margin: 0;
        }

        .brand-title .brand-genome {
            color: #f4f7f5 !important;
        }

        .brand-title .brand-scout {
            color: #68e0cf !important;
        }

        .brand-rule {
            width: min(360px, 60vw);
            height: 5px;
            border-radius: 999px;
            margin-top: 20px;
            background: linear-gradient(90deg, #68e0cf, #d7ff7a, rgba(104, 224, 207, 0));
        }

        .hero-card {
            border: 1px solid var(--line);
            background: linear-gradient(135deg, rgba(13, 29, 31, 0.96), rgba(12, 39, 41, 0.88));
            border-radius: 28px;
            padding: 30px 34px;
            margin-bottom: 24px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.28);
        }

        .eyebrow {
            color: var(--accent-2);
            font-size: 0.82rem;
            letter-spacing: 0.13em;
            text-transform: uppercase;
            font-weight: 800;
            margin-bottom: 10px;
        }

        .hero-title {
            font-size: 4.1rem;
            line-height: 0.95;
            font-weight: 900;
            letter-spacing: -0.06em;
            margin: 0;
        }

        .hero-subtitle {
            color: var(--muted);
            font-size: 1.08rem;
            max-width: 920px;
            margin-top: 18px;
            line-height: 1.55;
        }

        .badge-row {
            display: flex;
            flex-wrap: wrap;
            gap: 10px;
            margin-top: 24px;
        }

        .badge {
            border: 1px solid rgba(104, 224, 207, 0.28);
            background: rgba(104, 224, 207, 0.08);
            color: #dffff9;
            padding: 8px 12px;
            border-radius: 999px;
            font-size: 0.86rem;
            font-weight: 700;
        }

        .metric-card {
            border: 1px solid var(--line);
            background: rgba(18, 41, 44, 0.82);
            border-radius: 20px;
            padding: 18px 20px;
            min-height: 138px;
            box-sizing: border-box;
        }

        .metric-label {
            color: var(--muted);
            font-size: 0.9rem;
            font-weight: 800;
            text-transform: uppercase;
            letter-spacing: 0.08em;
        }

        .metric-value {
            font-size: 2.35rem;
            font-weight: 850;
            margin-top: 14px;
            letter-spacing: -0.04em;
            white-space: nowrap;
        }

        .metric-note {
            color: var(--muted);
            font-size: 0.82rem;
            margin-top: 10px;
            white-space: nowrap;
        }

        .screen-reader-summary {
            border: 1px dashed rgba(215,255,122,0.45);
            border-radius: 16px;
            padding: 14px 16px;
            background: rgba(215,255,122,0.06);
            margin: 14px 0 20px 0;
            line-height: 1.6;
        }

        .interpretation-card {
            border-left: 5px solid var(--accent);
            background: rgba(104, 224, 207, 0.08);
            border-radius: 16px;
            padding: 16px 18px;
            margin: 14px 0;
            color: #eafffb;
            line-height: 1.6;
        }

        .ui-note {
            color: var(--muted);
            font-size: 0.95rem;
            line-height: 1.6;
        }

        div[data-testid="stTabs"] button p {
            font-weight: 750;
            font-size: 0.98rem;
        }

        div[data-testid="stTabs"] button[aria-selected="true"] {
            border-bottom-color: var(--accent) !important;
            color: var(--accent) !important;
        }

        div[data-testid="stDataFrame"] {
            border-radius: 16px;
            overflow: hidden;
        }

        div[data-testid="stExpander"] {
            margin-top: 16px;
        }

        textarea, input {
            border-radius: 16px !important;
        }

        div[data-baseweb="select"] > div {
            border-color: rgba(255,255,255,0.16) !important;
            box-shadow: none !important;
            outline: none !important;
            border-radius: 16px !important;
        }

        div[data-baseweb="select"] > div:hover {
            border-color: rgba(104, 224, 207, 0.45) !important;
        }

        div[data-baseweb="select"] > div:focus-within {
            border-color: rgba(104, 224, 207, 0.85) !important;
            box-shadow: 0 0 0 3px rgba(104, 224, 207, 0.16) !important;
        }

        div[data-baseweb="select"] input {
            caret-color: transparent !important;
        }

        div[data-baseweb="select"] input:focus,
        div[data-baseweb="select"] input:focus-visible {
            outline: none !important;
            box-shadow: none !important;
            caret-color: transparent !important;
        }

        div[data-baseweb="popover"] {
            border-radius: 16px !important;
            overflow: hidden !important;
        }

        div[role="option"] {
            border-radius: 10px !important;
        }

        .stButton > button, .stDownloadButton > button {
            border-radius: 999px;
            border: 1px solid rgba(104,224,207,0.35);
            background: rgba(104,224,207,0.10);
            color: #eafffb;
            font-weight: 750;
        }

        .stAlert {
            border-radius: 18px;
        }

        .workflow-grid {
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: 12px;
            margin: 2px 0 24px 0;
        }

        .workflow-step {
            border: 1px solid var(--line);
            background: rgba(13, 29, 31, 0.64);
            border-radius: 18px;
            padding: 14px 16px;
            min-height: 92px;
        }

        .workflow-number {
            color: var(--accent-2);
            font-size: 0.78rem;
            font-weight: 850;
            letter-spacing: 0.11em;
            text-transform: uppercase;
            margin-bottom: 8px;
        }

        .workflow-title {
            color: var(--text);
            font-size: 1rem;
            font-weight: 820;
            margin-bottom: 4px;
        }

        .workflow-desc {
            color: var(--muted);
            font-size: 0.84rem;
            line-height: 1.35;
        }

        .section-kicker {
            color: var(--accent-2);
            font-size: 0.78rem;
            font-weight: 850;
            letter-spacing: 0.12em;
            text-transform: uppercase;
            margin-bottom: -8px;
        }

        *:focus-visible {
            outline: 3px solid var(--accent-2) !important;
            outline-offset: 3px !important;
            border-radius: 8px;
        }

        button:focus-visible, textarea:focus-visible, input:focus-visible {
            box-shadow: 0 0 0 4px rgba(215, 255, 122, 0.22) !important;
        }

        div[data-baseweb="select"] input:focus,
        div[data-baseweb="select"] input:focus-visible {
            outline: none !important;
            box-shadow: none !important;
            caret-color: transparent !important;
        }

        @media (max-width: 900px) {
            .hero-title { font-size: 2.8rem; }
            .brand-title { font-size: 3.2rem; }
            .hero-card { padding: 26px; }
            .metric-card { margin-bottom: 12px; }
            .workflow-grid { grid-template-columns: 1fr; }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )