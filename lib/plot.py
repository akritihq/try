"""Matplotlib helpers styled to match the akriti.io dark theme.

All figures use:
    bg     : #0a0a0f
    text   : #e8e8ec
    primary: #7B8FFF (H_0 / point cloud)
    accent : #FF6B6B (H_1 / highlighted features)
    muted  : #6a6f7a (axes, diagonal)
"""

from __future__ import annotations

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

from .compute import Diagram

BG = "#0a0a0f"
SURFACE = "#14151b"
TEXT = "#e8e8ec"
PRIMARY = "#7B8FFF"
ACCENT = "#FF6B6B"
MUTED = "#6a6f7a"
LINE = "#2a2d33"


def _apply_dark(ax: plt.Axes) -> None:
    ax.set_facecolor(BG)
    for spine in ax.spines.values():
        spine.set_color(LINE)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.xaxis.label.set_color(MUTED)
    ax.yaxis.label.set_color(MUTED)
    ax.title.set_color(TEXT)


def plot_pointcloud(X: np.ndarray) -> plt.Figure:
    """Render a 2D / 3D point cloud."""
    if X.shape[1] == 2:
        fig, ax = plt.subplots(figsize=(5.0, 5.0), dpi=110)
        fig.patch.set_facecolor(BG)
        _apply_dark(ax)
        ax.scatter(X[:, 0], X[:, 1], s=10, c=PRIMARY, alpha=0.85, edgecolors="none")
        ax.set_aspect("equal")
        ax.set_xlabel("x"); ax.set_ylabel("y")
    elif X.shape[1] == 3:
        fig = plt.figure(figsize=(5.0, 5.0), dpi=110)
        fig.patch.set_facecolor(BG)
        ax = fig.add_subplot(111, projection="3d")
        ax.set_facecolor(BG)
        ax.scatter(X[:, 0], X[:, 1], X[:, 2], s=10, c=PRIMARY, alpha=0.85)
        for axis_name in ("x", "y", "z"):
            getattr(ax, f"set_{axis_name}label")(axis_name, color=MUTED)
        ax.tick_params(colors=MUTED, labelsize=8)
        # 3D pane backgrounds
        for pane in (ax.xaxis.pane, ax.yaxis.pane, ax.zaxis.pane):
            pane.set_facecolor(BG)
            pane.set_edgecolor(LINE)
    else:
        raise ValueError(f"Can only plot 2D or 3D point clouds, got {X.shape[1]}D")
    fig.tight_layout()
    return fig


def plot_diagram(d: Diagram) -> plt.Figure:
    """Render the persistence diagram with H_0 (blue) and H_1 (red) overlaid."""
    fig, ax = plt.subplots(figsize=(5.0, 5.0), dpi=110)
    fig.patch.set_facecolor(BG)
    _apply_dark(ax)

    if len(d.points) == 0:
        ax.text(0.5, 0.5, "No features", ha="center", va="center",
                color=MUTED, transform=ax.transAxes)
        return fig

    # Diagonal
    lim = float(d.max_edge) * 1.05
    ax.plot([0, lim], [0, lim], color=MUTED, linestyle="--", linewidth=0.8, alpha=0.7)

    # H_0 points (blue)
    h0 = d.h0
    if len(h0):
        ax.scatter(h0[:, 0], h0[:, 1], s=28, c=PRIMARY, alpha=0.85,
                   edgecolors="none", label="H₀ (components)")
    # H_1 points (red, slightly larger)
    h1 = d.h1
    if len(h1):
        ax.scatter(h1[:, 0], h1[:, 1], s=42, c=ACCENT, alpha=0.95,
                   edgecolors="none", label="H₁ (cycles)")

    ax.set_xlim(0, lim)
    ax.set_ylim(0, lim)
    ax.set_xlabel("birth")
    ax.set_ylabel("death")
    ax.set_aspect("equal")
    leg = ax.legend(facecolor=SURFACE, edgecolor=LINE, labelcolor=TEXT,
                    fontsize=9, loc="lower right", framealpha=0.9)
    fig.tight_layout()
    return fig
