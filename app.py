import streamlit as st
import asyncio
import subprocess
import sys
import os
import pandas as pd
from scraper import run_scraper, save_csv, OUTPUT

# ─── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Staffing Scraper",
    page_icon="🏢",
    layout="wide",
)

# ─── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

*, body, [class*="css"] { font-family: 'Inter', sans-serif; }
#MainMenu, footer, header { visibility: hidden; }

.stApp { background: #0d1117; }
.block-container { padding: 2.5rem 3rem; max-width: 1200px; }

/* ── Header ── */
.header { margin-bottom: 2rem; }
.header h1 {
    font-size: 2.2rem; font-weight: 700; color: #f0f6fc;
    margin: 0 0 0.4rem;
}
.header p { color: #8b949e; font-size: 1rem; margin: 0; }

/* ── Stat cards ── */
.stats { display: flex; gap: 1rem; margin: 1.5rem 0; }
.stat {
    flex: 1;
    background: #161b22;
    border: 1px solid #30363d;
    border-radius: 10px;
    padding: 1.2rem 1.4rem;
}
.stat .num { font-size: 1.9rem; font-weight: 700; color: #58a6ff; }
.stat .lbl { font-size: 0.78rem; color: #8b949e; text-transform: uppercase;
             letter-spacing: .8px; margin-top: 2px; }

/* ── Buttons ── */
.stButton > button {
    background: #238636; color: #fff; border: 1px solid #2ea043;
    border-radius: 8px; padding: .6rem 1.6rem;
    font-size: .95rem; font-weight: 600;
    transition: background .2s;
}
.stButton > button:hover { background: #2ea043; }

.stDownloadButton > button {
    background: #1f6feb; color: #fff; border: 1px solid #388bfd;
    border-radius: 8px; padding: .6rem 1.6rem;
    font-size: .95rem; font-weight: 600;
}
.stDownloadButton > button:hover { background: #388bfd; }

/* ── Search box ── */
.stTextInput input {
    background: #161b22; border: 1px solid #30363d;
    color: #f0f6fc; border-radius: 8px;
}

/* ── Status banners ── */
.banner {
    border-radius: 8px; padding: .9rem 1.2rem;
    font-size: .92rem; margin: .8rem 0;
}
.info    { background:#0d2136; border:1px solid #1f6feb; color:#79c0ff; }
.success { background:#0d2119; border:1px solid #238636; color:#56d364; }
.warn    { background:#1c1700; border:1px solid #9e6a03; color:#e3b341; }
.error   { background:#210d0d; border:1px solid #da3633; color:#ff7b72; }

/* ── Table ── */
.stDataFrame { border-radius: 10px; overflow: hidden; }
</style>
""", unsafe_allow_html=True)


# ─── Install Playwright browser once ─────────────────────────────────────────
@st.cache_resource(show_spinner=False)
def install_browser():
    subprocess.run(
        [sys.executable, "-m", "playwright", "install", "chromium"],
        capture_output=True,
    )


# ─── Load existing CSV ────────────────────────────────────────────────────────
def load_results():
    if os.path.exists(OUTPUT):
        df = pd.read_csv(OUTPUT)
        return df if not df.empty else None
    return None


# ─── Header ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="header">
  <h1>🏢 EasyLeadz Staffing Scraper</h1>
  <p>Extracts US staffing companies with <strong>11–50 employees</strong> — name, domain, description & headcount</p>
</div>
""", unsafe_allow_html=True)

# ─── Action row ───────────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns([1, 1, 1, 3])

with c1:
    max_leads = st.number_input("Max leads", min_value=1, max_value=500, value=50, step=10)

with c2:
    st.markdown("<br>", unsafe_allow_html=True)
    scrape_clicked = st.button("▶  Run Scraper")

df = load_results()

with c3:
    if df is not None:
        st.download_button(
            "⬇  Download CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="staffing_companies.csv",
            mime="text/csv",
        )
    else:
        st.button("⬇  Download CSV", disabled=True)

# ─── Run ──────────────────────────────────────────────────────────────────────
if scrape_clicked:
    install_browser()
    status = st.empty()

    def update(msg):
        status.markdown(f'<div class="banner info">🔄 {msg}</div>', unsafe_allow_html=True)

    try:
        data = asyncio.run(run_scraper(progress_callback=update, max_results=max_leads))
        if data:
            save_csv(data)
            df = load_results()
            status.markdown(
                f'<div class="banner success">✅ Found <strong>{len(data)}</strong> companies with headcount 11–50</div>',
                unsafe_allow_html=True,
            )
        else:
            status.markdown(
                '<div class="banner warn">⚠️ No 11–50 headcount companies found. The page layout may have changed.</div>',
                unsafe_allow_html=True,
            )
    except Exception as e:
        status.markdown(
            f'<div class="banner error">❌ Error: {e}</div>',
            unsafe_allow_html=True,
        )

# ─── Stats + table ────────────────────────────────────────────────────────────
if df is not None:
    total       = len(df)
    with_domain = int(df["company_domain"].apply(lambda x: str(x).startswith("http")).sum())
    with_desc   = int(df["company_description"].apply(lambda x: bool(str(x).strip())).sum())

    st.markdown(f"""
    <div class="stats">
      <div class="stat"><div class="num">{total}</div><div class="lbl">Companies</div></div>
      <div class="stat"><div class="num">{with_domain}</div><div class="lbl">With Domain</div></div>
      <div class="stat"><div class="num">{with_desc}</div><div class="lbl">With Description</div></div>
      <div class="stat"><div class="num">11–50</div><div class="lbl">Headcount</div></div>
    </div>
    """, unsafe_allow_html=True)

    search = st.text_input("🔎  Filter results", placeholder="Search by name, domain or description…")
    if search:
        mask = df.apply(lambda r: search.lower() in r.to_string().lower(), axis=1)
        display = df[mask]
    else:
        display = df

    st.caption(f"Showing {len(display)} of {total} companies")

    st.dataframe(
        display,
        use_container_width=True,
        hide_index=True,
        height=520,
        column_config={
            "company_name":        st.column_config.Column("Company Name", width="medium"),
            "company_domain":      st.column_config.LinkColumn("Domain", width="medium"),
            "company_description": st.column_config.Column("Description", width="large"),
            "company_headcount":   st.column_config.Column("Headcount", width="small"),
        },
    )
else:
    st.markdown(
        '<div class="banner info" style="margin-top:2rem; text-align:center">'
        '👆 Click <strong>Run Scraper</strong> to pull the latest data from EasyLeadz'
        '</div>',
        unsafe_allow_html=True,
    )
