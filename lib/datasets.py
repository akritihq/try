"""Built-in demo point clouds for the playground.

Each generator returns a (n, d) numpy array. Seeds are fixed so the
demos are reproducible across reloads.
"""

from __future__ import annotations

import numpy as np


def noisy_circle(n: int = 200, noise: float = 0.05, seed: int = 0) -> np.ndarray:
    """A unit circle in R^2 with Gaussian noise. One H_1 cycle expected."""
    rng = np.random.default_rng(seed)
    theta = rng.uniform(0, 2 * np.pi, size=n)
    pts = np.column_stack([np.cos(theta), np.sin(theta)])
    pts += rng.normal(scale=noise, size=pts.shape)
    return pts.astype(np.float64)


def two_linked_circles(n: int = 240, noise: float = 0.04, seed: int = 1) -> np.ndarray:
    """Two disjoint circles in R^2 — should yield 2 H_0 components and 2 H_1 cycles."""
    rng = np.random.default_rng(seed)
    half = n // 2
    theta1 = rng.uniform(0, 2 * np.pi, size=half)
    theta2 = rng.uniform(0, 2 * np.pi, size=n - half)
    c1 = np.column_stack([np.cos(theta1), np.sin(theta1)]) + np.array([-1.6, 0.0])
    c2 = np.column_stack([np.cos(theta2), np.sin(theta2)]) + np.array([+1.6, 0.0])
    pts = np.vstack([c1, c2])
    pts += rng.normal(scale=noise, size=pts.shape)
    return pts.astype(np.float64)


def swiss_roll(n: int = 300, noise: float = 0.0, seed: int = 2) -> np.ndarray:
    """A Swiss-roll-like 2D projection (no H_1 in this projection — for contrast)."""
    rng = np.random.default_rng(seed)
    t = 1.5 * np.pi * (1 + 2 * rng.uniform(size=n))
    x = t * np.cos(t)
    y = t * np.sin(t)
    pts = np.column_stack([x, y]) / 10.0
    if noise > 0:
        pts += rng.normal(scale=noise, size=pts.shape)
    return pts.astype(np.float64)


def torus_sample(n: int = 400, R: float = 2.0, r: float = 0.7, seed: int = 3) -> np.ndarray:
    """Points sampled from a torus surface in R^3 — should yield 2 significant H_1 cycles."""
    rng = np.random.default_rng(seed)
    u = rng.uniform(0, 2 * np.pi, size=n)
    v = rng.uniform(0, 2 * np.pi, size=n)
    x = (R + r * np.cos(v)) * np.cos(u)
    y = (R + r * np.cos(v)) * np.sin(u)
    z = r * np.sin(v)
    return np.column_stack([x, y, z]).astype(np.float64)


REGISTRY = {
    "Noisy circle (R²)":       lambda: noisy_circle(n=200, noise=0.06),
    "Two disjoint circles (R²)": lambda: two_linked_circles(n=240, noise=0.04),
    "Swiss roll (R²)":         lambda: swiss_roll(n=300),
    "Torus surface (R³)":      lambda: torus_sample(n=400),
}
