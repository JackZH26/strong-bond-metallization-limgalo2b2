#!/usr/bin/env python3
"""Deterministic generator for the 7-atom polar hexagonal P3m1-S2 (#156) seeds
and isostructural Ga controls (zero external dependencies).

Usage:
    python3 scripts/reproduce_s2_seed_generator.py
"""
from __future__ import annotations

import math
from pathlib import Path

SEEDS = {
    "LiMgAlO2B2_S2": ("Al", "Li", "Mg", 2.981, 8.586),
    "Li2AlO2B2_S2":  ("Al", "Li", "Li", 2.880, 8.550),
    "NaMgAlO2B2_S2": ("Al", "Na", "Mg", 3.010, 9.100),
    "LiMgGaO2B2_S2": ("Ga", "Li", "Mg", 3.040, 8.650),
    "Li2GaO2B2_S2":  ("Ga", "Li", "Li", 2.940, 8.620),
    "NaMgGaO2B2_S2": ("Ga", "Na", "Mg", 3.070, 9.180),
}

# Unified P3m1 (#156) fractional coordinates (x, y, z) before DFT vc-relax
FRAC_TEMPLATE = [
    ("X3", 2.0 / 3.0, 1.0 / 3.0, 0.995),  # Al or Ga
    ("O",  0.0,       0.0,       0.900),  # O1 (apical toward M1)
    ("O",  1.0 / 3.0, 2.0 / 3.0, 0.132),  # O2 (triple-hollow toward M2)
    ("M1", 0.0,       0.0,       0.670),  # Li or Na
    ("B",  1.0 / 3.0, 2.0 / 3.0, 0.500),  # B1 honeycomb
    ("B",  2.0 / 3.0, 1.0 / 3.0, 0.498),  # B2 honeycomb
    ("M2", 0.0,       0.0,       0.306),  # Mg or Li
]


def hex_cell(a: float, c: float):
    return [
        (a, 0.0, 0.0),
        (-0.5 * a, 0.5 * math.sqrt(3.0) * a, 0.0),
        (0.0, 0.0, c),
    ]


def frac_to_cart(cell, f):
    return tuple(
        f[0] * cell[0][k] + f[1] * cell[1][k] + f[2] * cell[2][k]
        for k in range(3)
    )


def min_dist_pbc(cell, f1, f2):
    best = 1e9
    for ix in (-1, 0, 1):
        for iy in (-1, 0, 1):
            for iz in (-1, 0, 1):
                df = (f1[0] - f2[0] + ix, f1[1] - f2[1] + iy, f1[2] - f2[2] + iz)
                dc = frac_to_cart(cell, df)
                d = math.sqrt(dc[0] ** 2 + dc[1] ** 2 + dc[2] ** 2)
                if 1e-6 < d < best:
                    best = d
    return best


def verify_seeds() -> None:
    print("Deterministic P3m1-S2 (#156) seed geometry verification:")
    for name, (x3, m1, m2, a, c) in SEEDS.items():
        cell = hex_cell(a, c)
        atoms = []
        for sym, fx, fy, fz in FRAC_TEMPLATE:
            el = x3 if sym == "X3" else (m1 if sym == "M1" else (m2 if sym == "M2" else sym))
            atoms.append((el, (fx, fy, fz)))
        d_xo = min(min_dist_pbc(cell, atoms[0][1], atoms[i][1]) for i in (1, 2))
        d_bb = min_dist_pbc(cell, atoms[4][1], atoms[5][1])
        d_bo = min(min_dist_pbc(cell, atoms[i][1], atoms[j][1]) for i in (4, 5) for j in (1, 2))
        print(
            f"  {name:16s}  a={a:.3f} A  c={c:.3f} A  "
            f"min({x3}-O)={d_xo:.3f} A  min(B-B)={d_bb:.3f} A  min(B-O)={d_bo:.3f} A"
        )
        assert d_bo > 3.0, f"Unexpected short B-O contact in {name}"
        assert 1.60 < d_bb < 1.80, f"Unexpected B-B bond length in {name}"


if __name__ == "__main__":
    verify_seeds()
    print("PASS: All 6 P3m1-S2 prototype and Ga-control seeds verified.")
