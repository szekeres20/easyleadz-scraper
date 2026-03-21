# EasyLeadz Staffing Scraper

Scrapes US staffing companies with **11–50 employees** from EasyLeadz and exports to CSV. Includes a web UI built with Streamlit.

**Fields collected:** Company Name · Domain · Description · Headcount

## Quick Start

```bash
brew install python
cd ~/easyleadz-scraper
pip3 install -r requirements.txt
playwright install chromium
streamlit run app.py
```

See [SETUP.md](SETUP.md) for a full beginner-friendly guide.

## Deploy to Streamlit Cloud

Push to GitHub, then connect at [share.streamlit.io](https://share.streamlit.io).
The `packages.txt` and `runtime.txt` files handle cloud configuration automatically.

## Files

| File | Purpose |
|------|---------|
| `app.py` | Streamlit web UI |
| `scraper.py` | Playwright scraper logic |
| `requirements.txt` | Python dependencies |
| `packages.txt` | System packages for Streamlit Cloud |
| `runtime.txt` | Python version (3.11) |
| `SETUP.md` | Beginner setup guide |
