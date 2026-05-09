"""Akriti · Try — playground for topological data analysis.

A small Streamlit app that lets a user upload a point cloud (or pick a demo)
and see its persistence diagram + plain-English summary, computed via GUDHI.

Today: this is a thin wrapper around GUDHI with sensible defaults.
From August 2026: the same UX, powered by Akriti's closed-form filtration
selection and per-prediction certificates.
"""

from __future__ import annotations

import io

import numpy as np
import streamlit as st

from lib.compute import compute_persistence, MAX_POINTS
from lib.datasets import REGISTRY
from lib.plot import plot_diagram, plot_pointcloud
from lib.summary import summarise


def _gudhi_version() -> str:
    try:
        import gudhi
        return getattr(gudhi, "__version__", "unknown")
    except Exception:  # noqa: BLE001
        return "unknown"

# ─── Page setup ──────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="Akriti · Try",
    page_icon="assets/akriti-mark-dark.svg",
    layout="wide",
    initial_sidebar_state="collapsed",
    menu_items={
        "Get help": "https://akriti.io",
        "Report a bug": "https://github.com/akritihq/try/issues",
        "About": "Try Akriti — a free playground for topological data analysis.",
    },
)


# ─── Custom styling (matches the akriti.io closed-form theme) ────────────────

st.markdown(
    """
    <style>
      /* Inter + Eczar */
      @import url('https://rsms.me/inter/inter.css');
      @import url('https://fonts.googleapis.com/css2?family=Eczar:wght@500;600;700&display=swap');

      html, body, [class*="css"] {
        font-family: "Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
        letter-spacing: -0.005em;
      }

      /* Hero block */
      .akriti-hero {
        text-align: center;
        padding: 32px 0 16px;
        margin-bottom: 8px;
      }
      .akriti-hero img.mark {
        width: 64px; height: 64px;
        background: transparent !important;
        margin-bottom: 12px;
      }
      .akriti-hero .wordmark {
        font-family: "Eczar", "Cormorant Garamond", "Noto Serif", Georgia, serif;
        font-weight: 700;
        font-size: clamp(1.8rem, 3.5vw, 2.6rem);
        letter-spacing: 0.06em;
        background: linear-gradient(180deg, #ffffff 0%, #c2cbf0 100%);
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
        margin: 0 0 6px;
        line-height: 1;
      }
      .akriti-hero .tagline {
        color: #cfd2da;
        font-size: clamp(0.95rem, 1.4vw, 1.05rem);
        margin: 0 0 14px;
      }

      /* Honest-framing banner */
      .akriti-frame {
        background: rgba(123, 143, 255, 0.10);
        border: 1px solid rgba(123, 143, 255, 0.25);
        color: #cfd2da;
        padding: 12px 18px;
        border-radius: 8px;
        font-size: 13px;
        line-height: 1.55;
        margin: 0 0 24px;
        text-align: center;
      }
      .akriti-frame strong { color: #7B8FFF; }

      /* Subdued footer */
      .akriti-foot {
        margin-top: 48px;
        padding-top: 18px;
        border-top: 1px solid rgba(255,255,255,0.07);
        text-align: center;
        font-size: 12px;
        color: #6a6f7a;
      }
      .akriti-foot a { color: #7B8FFF; text-decoration: none; }
      .akriti-foot a:hover { text-decoration: underline; }

      /* Reduce default Streamlit chrome */
      header[data-testid="stHeader"] { background: transparent; }
      .block-container { padding-top: 1.5rem; max-width: 1100px; }
    </style>
    """,
    unsafe_allow_html=True,
)


# ─── Hero + frame ────────────────────────────────────────────────────────────

# Streamlit serves files from the working dir; reference the SVG directly.
st.markdown(
    """
    <div class="akriti-hero">
      <img class="mark" src="https://akriti.io/branding/akriti-mark-dark.svg" alt="Akriti">
      <h1 class="wordmark">ĀKRITI · TRY</h1>
      <p class="tagline">Upload your data. See its topology.</p>
    </div>
    <div class="akriti-frame">
      <strong>Today:</strong> powered by GUDHI directly. &nbsp;<strong>From August 2026:</strong>
      powered by Akriti, with closed-form filtration selection and per-prediction certificates.
      &nbsp;<a href="https://akriti.io" style="color:#7B8FFF;">akriti.io →</a>
    </div>
    """,
    unsafe_allow_html=True,
)


# ─── Input ───────────────────────────────────────────────────────────────────

st.markdown("##### Choose data")

mode = st.radio(
    "Source",
    ["Built-in example", "Upload CSV"],
    horizontal=True,
    label_visibility="collapsed",
)

X: np.ndarray | None = None
input_label: str = ""

if mode == "Built-in example":
    name = st.selectbox("Demo dataset", list(REGISTRY.keys()), index=0)
    X = REGISTRY[name]()
    input_label = name
else:
    f = st.file_uploader(
        "CSV with two columns (x, y) or three columns (x, y, z) — no header required",
        type=["csv"],
        accept_multiple_files=False,
    )
    if f is not None:
        try:
            data = np.loadtxt(io.StringIO(f.getvalue().decode("utf-8")), delimiter=",")
            if data.ndim == 1:
                st.error("Expected at least two columns (x, y). Got a single column.")
            elif data.shape[1] not in (2, 3):
                st.error(f"Expected 2 or 3 columns, got {data.shape[1]}.")
            elif len(data) < 5:
                st.error("Need at least 5 points to compute meaningful persistence.")
            else:
                X = data.astype(np.float64)
                input_label = f.name
                if len(X) > MAX_POINTS:
                    st.info(
                        f"Your input has {len(X):,} points; subsampling to {MAX_POINTS:,} "
                        "for tractability. (The full Akriti library will GPU-batch this.)"
                    )
        except Exception as exc:  # noqa: BLE001
            st.error(f"Couldn't parse the CSV: {exc}")


# ─── Compute + render ────────────────────────────────────────────────────────

if X is not None:
    st.markdown(f"##### Analysing: `{input_label}` &nbsp;·&nbsp; {len(X):,} points in R^{X.shape[1]}")

    with st.spinner("Computing persistence via GUDHI…"):
        diagram = compute_persistence(X)

    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown("**Your data**")
        st.pyplot(plot_pointcloud(X), clear_figure=True)
    with col2:
        st.markdown("**Persistence diagram**")
        st.pyplot(plot_diagram(diagram), clear_figure=True)

    st.markdown("##### Summary")
    st.markdown(summarise(diagram), unsafe_allow_html=False)

    with st.expander("Diagram detail"):
        st.markdown(
            f"- **H₀ features** (connected components): {len(diagram.h0)}\n"
            f"- **H₁ features** (cycles): {len(diagram.h1)}\n"
            f"- **Max edge length** (auto-selected): {diagram.max_edge:.4f}\n"
            f"- **Filtration**: Vietoris–Rips on {len(X):,} points\n"
            f"- **Computed by**: GUDHI {_gudhi_version()}"
        )


# ─── Footer ──────────────────────────────────────────────────────────────────

st.markdown(
    """
    <div class="akriti-foot">
      Akriti · Try &nbsp;·&nbsp; <a href="https://akriti.io">akriti.io</a> &nbsp;·&nbsp;
      <a href="https://github.com/akritihq/try">github.com/akritihq/try</a> &nbsp;·&nbsp;
      Apache-2.0
    </div>
    """,
    unsafe_allow_html=True,
)
