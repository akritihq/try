"""GUDHI persistence computation, wrapped to keep the Streamlit app simple.

The wrappers cap inputs so a single user can't OOM the playground:
    * MAX_POINTS         : truncates large inputs
    * MAX_DIMENSION      : H_0 and H_1 only
    * max_edge_length    : auto-set from the data's pairwise-distance percentile
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Tuple

import numpy as np
from scipy.spatial.distance import pdist

MAX_POINTS = 800       # Rips on > ~1k points gets slow at edge_length covering H_1
MAX_DIMENSION = 2      # 2-skeleton: enough for H_0 + H_1


@dataclass
class Diagram:
    """Persistence diagram in a flat, easy-to-handle form."""
    points: np.ndarray   # shape (k, 3): birth, death, dim
    max_edge: float      # max edge length used for the Rips filtration

    @property
    def h0(self) -> np.ndarray:
        return self.points[self.points[:, 2] == 0][:, :2]

    @property
    def h1(self) -> np.ndarray:
        return self.points[self.points[:, 2] == 1][:, :2]

    def top(self, n: int) -> "Diagram":
        """Return the top-n features by persistence (death - birth)."""
        if len(self.points) == 0:
            return self
        persist = self.points[:, 1] - self.points[:, 0]
        # Treat infinite-death features as maximally persistent
        persist = np.where(np.isinf(persist), np.inf, persist)
        idx = np.argsort(-persist)[:n]
        return Diagram(self.points[idx], self.max_edge)


def auto_max_edge(X: np.ndarray, percentile: float = 60.0) -> float:
    """Heuristic: max edge length = a percentile of pairwise distances.

    Lower percentile = faster but misses larger cycles; ~60% is a good
    default for clean point clouds. Computed from a random subsample
    for speed when n is large.
    """
    n = len(X)
    if n > 200:
        rng = np.random.default_rng(0)
        idx = rng.choice(n, size=200, replace=False)
        sample = X[idx]
    else:
        sample = X
    d = pdist(sample)
    return float(np.percentile(d, percentile))


def compute_persistence(X: np.ndarray) -> Diagram:
    """Compute Vietoris–Rips persistence on X via GUDHI.

    Caps |X| at MAX_POINTS by uniform random subsampling for tractability.
    """
    import gudhi  # imported here so the module is importable without gudhi during dev

    if len(X) > MAX_POINTS:
        rng = np.random.default_rng(0)
        idx = rng.choice(len(X), size=MAX_POINTS, replace=False)
        X = X[idx]

    max_edge = auto_max_edge(X)
    rips = gudhi.RipsComplex(points=X, max_edge_length=max_edge)
    st = rips.create_simplex_tree(max_dimension=MAX_DIMENSION)
    raw = st.persistence()

    rows: List[Tuple[float, float, int]] = []
    for dim, (b, d) in raw:
        if dim > MAX_DIMENSION - 1:
            continue
        # Replace infinite death with the max edge length for plotting
        d_capped = max_edge if np.isinf(d) else d
        rows.append((b, d_capped, dim))

    pts = np.array(rows, dtype=np.float64) if rows else np.zeros((0, 3))
    return Diagram(pts, max_edge)
