# Step-by-Step Setup Guide
> For complete beginners — follow every step in order.

---

## STEP 1 — Install Homebrew (Mac package manager)

Open **Terminal** (press `Cmd + Space`, type "Terminal", hit Enter).

Paste this and press Enter:
```
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
```
- It will ask for your Mac password — type it (you won't see it, that's normal) and press Enter.
- This takes 2–5 minutes.

---

## STEP 2 — Install Python

In the same Terminal window, paste:
```
brew install python
```
Press Enter and wait until it finishes.

Confirm it worked:
```
python3 --version
```
You should see something like `Python 3.11.x`.

---

## STEP 3 — Navigate to the project folder

```
cd ~/easyleadz-scraper
```

---

## STEP 4 — Install project dependencies

```
pip3 install -r requirements.txt
```
This installs Streamlit, Playwright, and Pandas. Takes 1–2 minutes.

---

## STEP 5 — Install the browser Playwright needs

```
playwright install chromium
```
This downloads a headless browser used for scraping. Takes 1–2 minutes.

---

## STEP 6 — Run the app

```
streamlit run app.py
```

Your browser will automatically open to **http://localhost:8501**

---

## STEP 7 — Use the app

1. Click **▶ Run Scraper** — wait 1–3 minutes while it scrapes
2. Results appear in a table on screen
3. Click **⬇ Download CSV** to save the file to your computer

---

## How to run it again next time

Just open Terminal and run:
```
cd ~/easyleadz-scraper
streamlit run app.py
```

---

## Uploading to GitHub (optional)

1. Create a free account at https://github.com
2. Click **New repository**, name it `easyleadz-scraper`, click **Create**
3. In Terminal:
```
cd ~/easyleadz-scraper
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/easyleadz-scraper.git
git push -u origin main
```
Replace `YOUR_USERNAME` with your GitHub username.

---

## Deploying to Streamlit Cloud (optional, makes it a live website)

1. Upload to GitHub first (see above)
2. Go to https://share.streamlit.io and sign in with GitHub
3. Click **New app**
4. Select your `easyleadz-scraper` repository
5. Set **Main file path** to `app.py`
6. Click **Deploy**

Your app will be live at a public URL in ~2 minutes.
