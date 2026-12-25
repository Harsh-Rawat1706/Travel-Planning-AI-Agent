import os
import streamlit as st
from datetime import datetime
from langchain_core.messages import HumanMessage
from main import app, DEFAULT_TRIP_DETAILS

st.set_page_config(
    page_title="AI Travel Planning System",
    page_icon="✈️",
    layout="wide"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

:root {
    --page: #07111d;
    --surface: #0d1a2a;
    --surface-raised: #112238;
    --border: rgba(149, 181, 216, 0.16);
    --text: #edf5ff;
    --muted: #9bb0c8;
    --accent: #70b7ff;
    --accent-strong: #287be0;
}

html, body, .stApp {
    font-family: 'Inter', sans-serif;
    color: var(--text);
    background:
        radial-gradient(ellipse at 12% 0%, rgba(35, 105, 174, 0.18), transparent 34rem),
        radial-gradient(ellipse at 92% 18%, rgba(24, 76, 134, 0.12), transparent 30rem),
        var(--page);
}
[data-testid="stAppViewContainer"] {
    background: transparent;
}
[data-testid="stAppViewContainer"] .main .block-container {
    max-width: 1220px;
    padding: 2rem 2.5rem 4rem;
}

.hero-wrapper {
    position: relative;
    height: 300px;
    margin-bottom: 2rem;
    border: 1px solid var(--border);
    border-radius: 24px;
    overflow: hidden;
    background: #10233a;
    box-shadow: 0 24px 70px rgba(0, 0, 0, 0.28);
}
.hero-wrapper::after {
    position: absolute;
    inset: 0;
    z-index: 1;
    background: linear-gradient(90deg, rgba(5, 14, 25, 0.94) 0%, rgba(5, 14, 25, 0.68) 48%, rgba(5, 14, 25, 0.16) 100%);
    content: "";
}
.hero-bg {
    width: 100%;
    height: 100%;
    object-fit: cover;
    display: block;
    filter: brightness(0.72) saturate(0.82);
    position: absolute;
    inset: 0;
}
.hero-content {
    position: relative;
    z-index: 2;
    height: 100%;
    display: flex;
    flex-direction: column;
    align-items: flex-start;
    justify-content: center;
    text-align: left;
    padding: clamp(1.5rem, 5vw, 4rem);
}
.hero-badge {
    background: rgba(72, 151, 231, 0.14);
    border: 1px solid rgba(112, 183, 255, 0.34);
    color: #a9d5ff !important;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 0.14em;
    text-transform: uppercase;
    padding: 0.42rem 0.85rem;
    border-radius: 20px;
    margin-bottom: 1rem;
    display: inline-block;
}
.hero-title {
    font-size: clamp(2rem, 4vw, 3.2rem);
    font-weight: 700;
    color: #ffffff;
    margin: 0 0 0.75rem;
    line-height: 1.2;
    letter-spacing: -0.035em;
}
.hero-sub {
    color: #c1d2e6;
    font-size: 1rem;
    line-height: 1.7;
    max-width: 620px;
}

.input-label {
    color: var(--accent);
    font-size: 0.74rem;
    font-weight: 600;
    letter-spacing: 0.13em;
    text-transform: uppercase;
    margin: 0.7rem 0 0.9rem;
}

div[data-testid="stButton"] button[kind="secondary"] {
    width: 100%;
    min-height: 2.9rem;
    padding: 0.55rem 0.75rem;
    border: 1px solid var(--border);
    border-radius: 12px;
    background: rgba(15, 31, 50, 0.82);
    color: #c6d8ed;
    font-size: 0.82rem;
    font-weight: 600;
    transition: border-color 160ms ease, background 160ms ease, transform 160ms ease;
}
div[data-testid="stButton"] button[kind="secondary"]:hover {
    border-color: rgba(112, 183, 255, 0.55);
    background: #142a43;
    color: #ffffff;
    transform: translateY(-1px);
}
div[data-testid="stButton"] button[kind="primary"] {
    width: 100%;
    min-height: 3.4rem;
    border: 1px solid rgba(145, 203, 255, 0.35);
    border-radius: 14px;
    background: linear-gradient(105deg, #287be0, #175bb5);
    color: #ffffff;
    font-size: 0.98rem;
    font-weight: 700;
    letter-spacing: 0.01em;
    box-shadow: 0 10px 28px rgba(25, 103, 194, 0.24);
    transition: filter 160ms ease, transform 160ms ease, box-shadow 160ms ease;
}
div[data-testid="stButton"] button[kind="primary"]:hover {
    filter: brightness(1.1);
    transform: translateY(-1px);
    box-shadow: 0 14px 32px rgba(25, 103, 194, 0.34);
}
div[data-testid="stButton"] button:focus-visible,
div[data-testid="stDownloadButton"] button:focus-visible {
    outline: 2px solid #9bd0ff !important;
    outline-offset: 3px;
}

[data-testid="stStatusWidget"] {
    background: rgba(13, 30, 49, 0.9) !important;
    border: 1px solid var(--border) !important;
    border-radius: 14px !important;
    color: var(--text) !important;
    box-shadow: 0 12px 32px rgba(0, 0, 0, 0.16);
}

.save-bar {
    background: rgba(13, 30, 49, 0.82);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 0.9rem 1.1rem;
    color: #b7cce3;
    font-size: 0.84rem;
}
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0b1725, #08111d) !important;
    border-right: 1px solid var(--border) !important;
}
.sidebar-chip {
    background: rgba(17, 34, 56, 0.74);
    border: 1px solid rgba(149, 181, 216, 0.12);
    border-radius: 10px;
    padding: 0.55rem 0.75rem;
    margin-bottom: 0.45rem;
    font-size: 0.82rem;
    color: #afc5de;
    transition: border-color 160ms ease, background 160ms ease;
}
.sidebar-chip:hover {
    border-color: rgba(112, 183, 255, 0.36);
    background: rgba(25, 49, 77, 0.86);
}
.sidebar-title {
    color: var(--text);
    font-size: 0.95rem;
    font-weight: 650;
    margin: 1rem 0 0.65rem;
}

section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] .stMarkdown {
    color: #b4c7dc;
}
section[data-testid="stSidebar"] hr,
hr {
    border-color: var(--border) !important;
}

.stTextInput label, .stTextArea label {
    color: #b4c9e0 !important;
    font-size: 0.84rem !important;
    font-weight: 600 !important;
}
.stTextInput input, .stTextArea textarea {
    background: rgba(9, 22, 36, 0.9) !important;
    border: 1px solid rgba(149, 181, 216, 0.23) !important;
    border-radius: 12px !important;
    color: var(--text) !important;
    font-size: 0.94rem !important;
    transition: border-color 160ms ease, box-shadow 160ms ease;
}
.stTextInput input {
    min-height: 2.9rem;
}
.stTextArea textarea {
    min-height: 7rem;
    resize: vertical !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: rgba(112, 183, 255, 0.75) !important;
    box-shadow: 0 0 0 3px rgba(54, 133, 216, 0.16) !important;
}
.stTextInput input::placeholder, .stTextArea textarea::placeholder {
    color: #7189a4 !important;
}

.stMarkdown p, .stMarkdown li, .stMarkdown td, .stMarkdown th {
    color: #c7d7e9;
    line-height: 1.75;
}
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
    color: var(--text);
    letter-spacing: -0.025em;
}
.stMarkdown h2 {
    margin-top: 1.8rem;
    padding-bottom: 0.55rem;
    border-bottom: 1px solid var(--border);
}
.stMarkdown a {
    color: #8ecaff !important;
    text-decoration: none;
}
.stMarkdown a:hover {
    color: #c1e3ff !important;
    text-decoration: underline;
}
.stMarkdown code {
    background: #12243a !important;
    color: #a9d5ff !important;
    padding: 0.15em 0.4em;
    border-radius: 5px;
}
.stAlert {
    background: rgba(17, 34, 56, 0.9) !important;
    border: 1px solid var(--border);
    border-radius: 12px !important;
}
.stAlert p, .stAlert div {
    color: var(--text) !important;
}

div[data-testid="stDownloadButton"] > button {
    min-height: 2.9rem;
    background: #132b45 !important;
    color: #e7f3ff !important;
    border: 1px solid rgba(112, 183, 255, 0.3) !important;
    border-radius: 11px !important;
    font-weight: 600 !important;
}
div[data-testid="stDownloadButton"] > button:hover {
    background: #1a3a5c !important;
    border-color: rgba(112, 183, 255, 0.6) !important;
}

#MainMenu, footer, [data-testid="stHeader"] {
    visibility: hidden;
}

@media (max-width: 760px) {
    [data-testid="stAppViewContainer"] .main .block-container {
        padding: 1.1rem 1rem 2.5rem;
    }
    .hero-wrapper {
        height: 260px;
        border-radius: 18px;
    }
    .hero-content {
        padding: 1.5rem;
    }
    .hero-sub {
        font-size: 0.9rem;
    }
}
</style>
""", unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("<div class='sidebar-title'>🌍 AI Travel Planning System</div>", unsafe_allow_html=True)
    st.markdown("---")

    thread_id = st.text_input("👤 User ID", value="Harsh",
                              help="Your session ID — keeps travel history across queries")

    st.markdown("<div class='sidebar-title'>Powered by</div>", unsafe_allow_html=True)
    for tech in ["🔗 LangGraph", "🧠 Groq · LLaMA 3.3 70B", "🐘 PostgreSQL", "🔍 Tavily Search", "✈️ AviationStack"]:
        st.markdown(f"<div class='sidebar-chip'>{tech}</div>", unsafe_allow_html=True)

    st.markdown("<div class='sidebar-title'>Agent Pipeline</div>", unsafe_allow_html=True)
    for step in ["① Flight Agent", "② Hotel Agent", "③ Itinerary Agent", "④ Final Agent"]:
        st.markdown(f"<div class='sidebar-chip'>{step}</div>", unsafe_allow_html=True)

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero-wrapper">
    <img class="hero-bg"
         src="https://images.unsplash.com/photo-1436491865332-7a61a109cc05?w=1400&q=80"
         alt="airplane above clouds"/>
    <div class="hero-content">
        <div class="hero-badge">✦ Multi-Agent AI System</div>
        <div class="hero-title">✈️ AI Travel Planning System</div>
        <div class="hero-sub">Your agents research the route and destination, then prepare one complete travel report with activities and places to visit.</div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Destination image strip ───────────────────────────────────────────────────
DESTINATIONS = [
    ("🇯🇵 Tokyo",     "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=300&q=70"),
    ("🇫🇷 Paris",     "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=300&q=70"),
    ("🇹🇭 Bangkok",   "https://images.unsplash.com/photo-1508009603885-50cf7c579365?w=300&q=70"),
    ("🇮🇹 Rome",      "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=300&q=70"),
    ("🇦🇪 Dubai",     "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?w=300&q=70"),
]

cols = st.columns(5)
for col, (name, img_url) in zip(cols, DESTINATIONS):
    with col:
        st.markdown(f"""
        <div style="border-radius:10px;overflow:hidden;position:relative;height:90px;cursor:pointer;">
            <img src="{img_url}" style="width:100%;height:100%;object-fit:cover;filter:brightness(0.55);" />
            <div style="position:absolute;bottom:8px;left:0;right:0;text-align:center;
                        color:#fff;font-size:0.8rem;font-weight:600;">{name}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ── Input ─────────────────────────────────────────────────────────────────────
st.markdown("<div class='input-label'>📍 Your route</div>", unsafe_allow_html=True)

origin_col, destination_col = st.columns(2)
with origin_col:
    origin_location = st.text_input(
        "Your current city and state/country",
        placeholder="e.g. Pune, Maharashtra, India",
        key="origin_location",
        autocomplete="off",
    )
with destination_col:
    destination_location = st.text_input(
        "Destination city and country",
        placeholder="e.g. Manali, Himachal Pradesh, India",
        key="destination_location",
        autocomplete="off",
    )

st.markdown(
    "<div class='input-label'>🗺️ Trip details (optional)</div>",
    unsafe_allow_html=True,
)

QUICK = [
    "7 days, family of 4, under ₹2L",
    "5-day sightseeing and food trip",
    "Weekend getaway for two",
    "10-day budget backpacking trip",
]
qcols = st.columns(len(QUICK))
quick_fill = ""
for qc, label in zip(qcols, QUICK):
    with qc:
        if st.button(label, key=f"q_{label}"):
            quick_fill = label

user_query = st.text_area(
    "",
    value=quick_fill,
    placeholder="Optional: e.g. one week, family of four, under ₹2 lakhs",
    height=100,
    label_visibility="collapsed",
)

generate = st.button(
    "🚀  Generate My Travel Plan",
    use_container_width=True,
    type="primary",
)

# ── Agent pipeline ────────────────────────────────────────────────────────────
AGENT_META = {
    "flight_agent":    ("✈️", "Flight Agent"),
    "hotel_agent":     ("🏨", "Hotel Agent"),
    "itinerary_agent": ("🗓️", "Itinerary Agent"),
    "final_agent":     ("🧠", "Final Agent"),
}

if generate:
    if not origin_location.strip() or not destination_location.strip():
        st.warning("Enter your current city and destination before generating a plan.")
    else:
        trip_details = user_query.strip() or DEFAULT_TRIP_DETAILS
        config = {"configurable": {"thread_id": thread_id}}
        collected = {"final_response": ""}
        agent_order = list(AGENT_META)

        st.markdown("---")
        with st.status("✈️ Flight Agent is working...", expanded=False) as progress:
            for chunk in app.stream(
                {
                    "messages": [HumanMessage(content=trip_details)],
                    "user_query": trip_details,
                    "origin": origin_location.strip(),
                    "destination": destination_location.strip(),
                    "flight_results": "",
                    "hotel_results": "",
                    "source_links": [],
                    "itinerary": "",
                    "llm_calls": 0,
                },
                config=config,
                stream_mode="updates",
            ):
                for node_name, state_update in chunk.items():
                    if node_name == "final_agent":
                        messages = state_update.get("messages", [])
                        collected["final_response"] = (
                            messages[-1].content if messages else ""
                        )
                        progress.update(
                            label="✅ Your travel report is ready",
                            state="complete",
                            expanded=False,
                        )
                        continue

                    next_index = agent_order.index(node_name) + 1
                    next_icon, next_label = AGENT_META[agent_order[next_index]]
                    _, current_label = AGENT_META[node_name]
                    progress.update(
                        label=(
                            f"✅ {current_label} complete · "
                            f"{next_icon} {next_label} working..."
                        ),
                        state="running",
                        expanded=False,
                    )

        if collected["final_response"]:
            st.markdown("## 🧠 Your Travel Report")
            st.markdown(collected["final_response"])
        else:
            st.warning("The agents finished, but no final report was returned.")

        # Save
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"travel_plan_{timestamp}.md"
        save_dir = os.path.join(os.path.dirname(__file__), "travel_plans")
        os.makedirs(save_dir, exist_ok=True)

        file_content = f"""# Travel Report
**From:** {origin_location.strip()}
**To:** {destination_location.strip()}
**Trip details:** {trip_details}
**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**User ID:** {thread_id}

---

{collected['final_response'] or 'No final report was returned.'}
"""
        with open(os.path.join(save_dir, filename), "w", encoding="utf-8") as f:
            f.write(file_content)

        dl_col, info_col = st.columns([1, 3])
        with dl_col:
            st.download_button("⬇️ Download Plan", data=file_content,
                               file_name=filename, mime="text/markdown",
                               use_container_width=True)
        with info_col:
            st.markdown(f"<div class='save-bar'>📁 Auto-saved → <code>travel_plans/{filename}</code></div>",
                        unsafe_allow_html=True)