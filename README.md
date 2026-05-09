# Akriti · Try

A free, no-install playground for topological data analysis. Live at **[try.akriti.io](https://try.akriti.io)**.

Upload a point cloud (or pick a built-in demo), see its persistence diagram and a plain-English summary of the topological features your data contains.

## What it does today

- Vietoris–Rips persistence on the input point cloud, computed via [GUDHI](https://gudhi.inria.fr/)
- Auto-selected `max_edge_length` (60th percentile of pairwise distances)
- Hard caps: 800 points after subsampling, dimensions 2 and 3 only, 10 MB upload limit
- Renders the input + persistence diagram with a plain-English summary of significant features

## What changes in August 2026

When [Akriti v0.0.1](https://akriti.io) ships, the GUDHI calls under the hood are replaced with the Akriti AutoML pipeline:

- **Closed-form filtration & scale selection** (PLACE/PALACE Mahalanobis margin) — the library picks the right filtration, not just the right `max_edge`.
- **Per-prediction certificates** — the playground will report not just the diagram but a confidence bound on each detected feature.
- **Two-sample testing** — paste two samples, ask "are they topologically different?", get a p-value.

Same URL, same UX — strictly better answers.

## Local development

```bash
git clone git@github.com:akritihq/try.git
cd try
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The app opens at `http://localhost:8501`.

## Deployment

Hosted on [Streamlit Community Cloud](https://streamlit.io/cloud), auto-deployed on push to `main`.

### One-time setup

1. **Streamlit Cloud**: at [share.streamlit.io](https://share.streamlit.io), connect this GitHub repo, set entry point to `app.py`, deploy.
2. **Custom domain**: in the app's Streamlit Cloud settings, add custom domain `try.akriti.io`.
3. **DNS**: in the Cloudflare dashboard for `akriti.io`, add a CNAME record:
   - Name: `try`
   - Target: `<your-app-name>.streamlit.app`
   - Proxy status: **DNS only** (grey cloud — Cloudflare proxy interferes with Streamlit's WebSocket).
4. Wait ~5 min for the SSL certificate to provision. Verify at `https://try.akriti.io`.

## Project layout

```
try/
├── app.py                 # Streamlit entry point
├── requirements.txt       # streamlit, gudhi, numpy, matplotlib, scipy
├── runtime.txt            # python-3.11 (Streamlit Cloud)
├── .streamlit/
│   ├── config.toml        # dark theme matching akriti.io
│   └── secrets.toml       # placeholder (gitignored)
├── lib/
│   ├── __init__.py
│   ├── compute.py         # GUDHI Rips wrapper + Diagram dataclass
│   ├── plot.py            # matplotlib styled to brand
│   ├── summary.py         # diagram → plain English
│   └── datasets.py        # built-in demo data generators
├── assets/
│   └── akriti-mark-dark.svg
├── README.md
└── .gitignore
```

## Performance notes

The Streamlit Cloud free tier is 1 GB RAM. The app caps inputs at 800 points after random subsampling and disables homology dimensions above 1, both to keep the Vietoris–Rips computation under ~5 s for typical inputs. If you need more, install Akriti locally when v0.0.1 ships.

## Licence

Apache-2.0. See [akriti.io](https://akriti.io) for the broader project.

## Built on

- [GUDHI](https://gudhi.inria.fr/) (INRIA) — Vietoris–Rips computation
- [Streamlit](https://streamlit.io) — the UI framework
- [matplotlib](https://matplotlib.org) — diagram rendering
