---
title: Akriti · Try
emoji: 🪢
colorFrom: indigo
colorTo: red
sdk: streamlit
sdk_version: "1.32.0"
app_file: app.py
pinned: false
license: apache-2.0
short_description: Free playground for topological data analysis
---

# Akriti · Try

A free, no-install playground for topological data analysis. Live at **[try.akriti.io](https://try.akriti.io)**.

Upload a point cloud (or pick a built-in demo), see its persistence diagram and a plain-English summary of the topological features your data contains.

> The YAML block at the top of this README is read by Hugging Face Spaces to configure the deployment. It also tells GitHub to render the rest of the file as Markdown.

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

## Deployment — Hugging Face Spaces

The Space mirrors this GitHub repo and auto-deploys on push to `main`.

### One-time setup

**1. Create the Space.** At [huggingface.co/new-space](https://huggingface.co/new-space):
   - Owner: `akritihq` (create the org first at [huggingface.co/organizations/new](https://huggingface.co/organizations/new) if not done)
   - Name: `try`
   - Licence: Apache-2.0 (or read from this README's frontmatter)
   - SDK: Streamlit
   - Hardware: CPU basic (free tier)
   - Visibility: Public
   - Click **Create Space**

**2. Push the repo to the Space.** HF Spaces are git repositories. Add the Space as a remote and push:
   ```bash
   cd /Users/g26086076/GitHub/try
   git remote add hf https://huggingface.co/spaces/akritihq/try
   git push hf main
   ```
   Alternatively: in the Space's **Settings** → **Repository** → **Linked Repositories**, link `github.com/akritihq/try` and HF will auto-pull on every GitHub push. This avoids managing two remotes.

**3. Verify the build.** The Space builds in ~3–5 min (GUDHI compiles its C++ extension on first install). When the status turns green at `huggingface.co/spaces/akritihq/try`, click through and confirm the app runs.

**4. Add the custom domain.** In the Space's **Settings** → **Custom Domain**:
   - Enter `try.akriti.io`
   - HF gives you a CNAME target: `<your-space-id>.hf.space`

**5. Add the DNS record.** In the Cloudflare dashboard for `akriti.io`:
   - Type: `CNAME`
   - Name: `try`
   - Target: `<your-space-id>.hf.space` (the value HF gave you in step 4)
   - Proxy status: **DNS only** (grey cloud — Cloudflare's proxy interferes with HF's WebSocket / SSL)
   - TTL: Auto

**6. Verify in HF.** Back in the Space's Custom Domain settings, click **Verify**. SSL provisions in ~10 min. The site is live at `https://try.akriti.io`.

### Subsequent deploys

Just `git push` to `main` (and `git push hf main` if you didn't link GitHub in step 2). HF rebuilds and redeploys automatically.

### Alternative — Streamlit Community Cloud

Streamlit Community Cloud is the other free hosting option, but it does not support true custom domains on any tier — only `*.streamlit.app` subdomains. We chose HF Spaces for the custom-domain support; the same `app.py` runs unchanged on Streamlit Cloud if you ever need to switch.

## Project layout

```
try/
├── app.py                 # Streamlit entry point
├── requirements.txt       # streamlit, gudhi, numpy, matplotlib, scipy
├── runtime.txt            # python-3.11 (used locally; HF reads from frontmatter)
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
├── README.md              # this file (with HF Space frontmatter at top)
└── .gitignore
```

## Performance notes

The HF Spaces free tier (CPU basic) is 16 GB RAM and 2 vCPUs. The app caps inputs at 800 points after random subsampling and disables homology dimensions above 1, both to keep the Vietoris–Rips computation under ~5 s for typical inputs. If you need more, install Akriti locally when v0.0.1 ships.

## Licence

Apache-2.0. See [akriti.io](https://akriti.io) for the broader project.

## Built on

- [GUDHI](https://gudhi.inria.fr/) (INRIA) — Vietoris–Rips computation
- [Streamlit](https://streamlit.io) — the UI framework
- [matplotlib](https://matplotlib.org) — diagram rendering
- [Hugging Face Spaces](https://huggingface.co/spaces) — hosting
