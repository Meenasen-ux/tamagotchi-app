# Tamagotchi - Streamlit (Python-only)

A modular Tamagotchi built with Streamlit, Pillow, and sqlite3. Features:
- Pixel-art pet graphics generated with Pillow (animated GIF)
- Growth stages & personalities
- Mini-game (Rock–Paper–Scissors)
- Persistent state with SQLite

## Run locally
1. Create a virtualenv and install requirements:

```bash
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
```

2. Run Streamlit:

```bash
streamlit run app.py
```

## Push to GitHub
1. Create a new repo on GitHub.
2. Locally:

```bash
git init
git add .
git commit -m "Initial Tamagotchi app"
git branch -M main
git remote add origin https://github.com/<your-username>/<repo>.git
git push -u origin main
```

## Deploy to Streamlit Cloud
- Connect your GitHub repo to Streamlit Cloud and set the run command to `streamlit run app.py`.
