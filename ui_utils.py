import streamlit as st
from contextlib import contextmanager

def apply_legendary_styles():
    palettes = {
        "Sky Blue": ("#F2F7FC", "#5986B7", "#DCEBFA"),
        "Mint Green": ("#F1F8F4", "#4D886A", "#DCF0E0"),
        "Lavender": ("#F6F3FC", "#8068AE", "#E4E3FA")
    }

    theme = st.session_state.get("theme", "Sky Blue")
    bg, accent, soft = palettes.get(theme, palettes["Sky Blue"])

    css = """
    <style>
    :root {
        --ff-bg: BG_COLOR;
        --ff-accent: ACCENT_COLOR;
        --ff-soft: SOFT_COLOR;
        --ff-text: #304A67;
    }

    .stApp {
        background: radial-gradient(
            circle at top right, var(--ff-soft), transparent 45%
        ), var(--ff-bg);
    }

    html, body, .stApp {
        font-family: ui-rounded, 'Avenir Next', Arial, sans-serif;
    }

    h1, h2, h3, h4 {
        font-family: ui-rounded, 'Avenir Next', Arial, sans-serif !important;
        color: #304A67 !important;
        letter-spacing: -0.5px;
        text-transform: none !important;
    }

    .block-container {
        max-width: 1250px;
        padding-top: 3.5rem;
        padding-bottom: 3rem;
    }

    /* Main header */

    .ff-hero {
        background: linear-gradient(135deg, var(--ff-soft), #FFFFFF);
        border: 1px solid #D8E5F0;
        border-radius: 28px;
        padding: 28px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 20px;
        box-shadow: 0 6px 24px #304A6710;
    }

    .main-header {
        font-size: clamp(2rem, 4vw, 3.2rem) !important;
        font-weight: 800 !important;
        color: #304A67 !important;
        margin: 0 !important;
    }

    .sub-header {
        color: #627D98 !important;
        font-size: 1rem !important;
        letter-spacing: 0 !important;
        margin-top: 12px !important;
    }

    .ff-mascot {
        font-size: 75px;
        background: #FFFFFF;
        border-radius: 30px;
        width: 120px;
        height: 120px;
        display: flex;
        justify-content: center;
        align-items: center;
        animation: ff-float 3s ease-in-out infinite;
    }

    @keyframes ff-float {
        0%, 100% { transform: translateY(0); }
        50% { transform: translateY(-6px); }
    }

    @media (prefers-reduced-motion: reduce) {
        .ff-mascot { animation: none; }
    }

    /* Sidebar */

    section[data-testid="stSidebar"] {
        background: #E5EEF8 !important;
        border-right: 1px solid #D4E0ED;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }

    /* Buttons */

    .stButton > button,
    .stDownloadButton > button,
    .stFormSubmitButton > button {
        background: #FFFFFF;
        color: #304A67;
        border: 1px solid #D0DDEB;
        border-radius: 16px;
        padding: 10px 20px;
        font-weight: 600;
        transition: background 0.2s, transform 0.2s;
    }

    button[data-testid="baseButton-primary"],
    button[kind="primary"] {
        background: var(--ff-accent) !important;
        color: white !important;
        border: none !important;
    }

    .stButton > button:hover,
    .stDownloadButton > button:hover,
    .stFormSubmitButton > button:hover {
        background: var(--ff-soft);
        color: #304A67;
        border-color: var(--ff-accent);
        transform: translateY(-2px);
    }

    /* Input fields */

    .stTextInput input,
    .stNumberInput input,
    .stTextArea textarea {
        background: #FFFFFF !important;
        color: #304A67 !important;
        border-radius: 12px !important;
    }

    [data-baseweb="input"],
    [data-baseweb="textarea"],
    [data-baseweb="select"] > div {
        border-radius: 12px !important;
        background: #FFFFFF;
    }

    /* Dashboard navigation */

    .element-container:has(.ff-nav-anchor) {
        display: none;
    }

    :is(
        [role="radiogroup"][aria-label="Navigation"],
        .element-container:has(.ff-nav-anchor)
        + .element-container [role="radiogroup"]
    ) {
        display: grid !important;
        grid-template-columns: repeat(3, minmax(0, 1fr));
        gap: 12px;
    }

    :is(
        [role="radiogroup"][aria-label="Navigation"],
        .element-container:has(.ff-nav-anchor)
        + .element-container [role="radiogroup"]
    ) > label {
        background: #DCEBFA;
        border-radius: 18px;
        border: 2px solid transparent;
        padding: 18px 12px;
        margin: 0 !important;
        min-height: 65px;
    }

    [role="radiogroup"][aria-label="Navigation"] > label:nth-child(2),
    [role="radiogroup"][aria-label="Navigation"] > label:nth-child(6) {
        background: #DCF0E0;
    }

    [role="radiogroup"][aria-label="Navigation"] > label:nth-child(3) {
        background: #F8EBD6;
    }

    [role="radiogroup"][aria-label="Navigation"] > label:nth-child(4) {
        background: #E4E3FA;
    }

    :is(
        [role="radiogroup"][aria-label="Navigation"],
        .element-container:has(.ff-nav-anchor)
        + .element-container [role="radiogroup"]
    ) > label:has(input:checked) {
        border-color: var(--ff-accent);
        box-shadow: 0 3px 12px #304A6715;
    }

    /* Metrics */

    [data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #DCE6F1;
        border-radius: 20px;
        padding: 18px;
        box-shadow: 0 4px 15px #304A670A;
    }

    [data-testid="stMetricValue"] {
        color: var(--ff-accent) !important;
        font-weight: 750;
    }

    /* Expanders */

    [data-testid="stExpander"] {
        background: #FFFFFF;
        border-radius: 16px;
    }

    /* Chatbot */

    [data-testid="stChatMessage"] {
        background: #FFFFFF !important;
        border: 1px solid #DDE7F2;
        border-radius: 18px !important;
        padding: 16px !important;
        margin-bottom: 10px;
    }

    [data-testid="stChatMessage"]:nth-child(even) {
        background: var(--ff-soft) !important;
    }

    /* Status badges */

    .ff-status {
        background: white;
        border: 1px solid #DDE7F2;
        border-radius: 14px;
        padding: 12px;
        color: #304A67;
        font-weight: 600;
    }

    /* Progress bar */

    .stProgress [role="progressbar"] > div {
        background: var(--ff-accent);
        border-radius: 20px;
    }

    @media (max-width: 650px) {
        .ff-hero {
            padding: 18px;
        }

        .ff-mascot {
            width: 75px;
            height: 75px;
            font-size: 45px;
        }

        [role="radiogroup"][aria-label="Navigation"] {
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }
    }

    </style>
    """

    css = (
        css.replace("BG_COLOR", bg)
        .replace("ACCENT_COLOR", accent)
        .replace("SOFT_COLOR", soft)
    )

    st.markdown(css, unsafe_allow_html=True)


def render_legendary_header():
    st.markdown("""
    <div class="ff-hero">
        <div>
            <h1 class="main-header">Forever Fit ⚡</h1>
            <p class="sub-header">
                Small steps. Big gains.
            </p>
            <p style="color:#627D98;">
                Your personal AI fitness buddy
            </p>
        </div>
        <div class="ff-mascot">🤖</div>
    </div>
    """, unsafe_allow_html=True)


@contextmanager
def card_container(key=None):
    with st.container(border=True):
        yield


def render_status_badge(status, label):
    from html import escape
    icon = "🟢" if status else "🟠"

    st.markdown(
        f'<div class="ff-status">{icon} {escape(str(label))}</div>',
        unsafe_allow_html=True
    )

