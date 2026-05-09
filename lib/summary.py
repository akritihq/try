"""Diagram → plain-English summary.

Designed for a non-coder reader. Hides "H_0 / H_1" jargon by default,
but offers a one-line technical recap underneath.
"""

from __future__ import annotations

import numpy as np

from .compute import Diagram


def _significant(features: np.ndarray, threshold_frac: float = 0.10, max_edge: float = 1.0) -> np.ndarray:
    """Return features whose persistence exceeds threshold_frac × max_edge."""
    if len(features) == 0:
        return features
    persist = features[:, 1] - features[:, 0]
    threshold = threshold_frac * max_edge
    return features[persist >= threshold]


def summarise(d: Diagram, threshold_frac: float = 0.10) -> str:
    """Return a multi-line markdown summary of the diagram."""
    if len(d.points) == 0:
        return "**No topological features found.** The data may be too sparse or too uniform for the chosen scale."

    h0_sig = _significant(d.h0, threshold_frac, d.max_edge)
    h1_sig = _significant(d.h1, threshold_frac, d.max_edge)

    n_components = max(len(h0_sig), 1)  # at least 1 component if we have any data
    n_cycles = len(h1_sig)

    # Plain-English narrative
    lines: list[str] = []

    # Components line
    if n_components == 1:
        lines.append("Your data forms **one connected component**.")
    else:
        lines.append(f"Your data has **{n_components} connected components**.")

    # Cycles line
    if n_cycles == 0:
        lines.append("No significant cycles were detected.")
    elif n_cycles == 1:
        sizes = sorted((h1_sig[:, 1] - h1_sig[:, 0]).tolist(), reverse=True)
        lines.append(f"It contains **1 significant cycle** (persistence {sizes[0]:.3f}).")
    else:
        sizes = sorted((h1_sig[:, 1] - h1_sig[:, 0]).tolist(), reverse=True)
        size_str = ", ".join(f"{s:.3f}" for s in sizes[:5])
        more = "" if len(sizes) <= 5 else f" (plus {len(sizes) - 5} smaller)"
        lines.append(f"It contains **{n_cycles} significant cycles** with persistences {size_str}{more}.")

    # Technical recap
    lines.append("")
    lines.append(
        f"_Technical: {len(d.h0)} H₀ features, {len(d.h1)} H₁ features detected at the auto-selected scale "
        f"(max edge = {d.max_edge:.3f}). Significance threshold: {threshold_frac:.0%} of max edge._"
    )

    return "\n\n".join(lines)
