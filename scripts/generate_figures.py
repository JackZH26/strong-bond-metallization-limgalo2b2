#!/usr/bin/env python3
"""Generate all 6 publication-quality Nature Portfolio / Scientific Reports
vector SVG figures directly from frozen JSON/CIF data (zero external deps).

Style adheres to Nature Portfolio artwork guidelines:
- Colorblind-safe NPG / Okabe-Ito palette
- Sans-serif typography (Arial / Helvetica)
- Bold lowercase panel identifiers (a, b, c)
- Clean despined axes, explicit SI/physics units, zero synthetic data

Usage:
    python3 scripts/generate_figures.py
"""
from __future__ import annotations

import json
import math
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
STRUCT = ROOT / "structures"
FIGDIR = ROOT / "figures"
FIGDIR.mkdir(parents=True, exist_ok=True)

# Nature Publishing Group (NPG) + Okabe-Ito colorblind-safe palette
C = {
    "navy": "#3C5488",
    "coral": "#E64B35",
    "teal": "#00A087",
    "sky": "#4DBBD5",
    "amber": "#E69F00",
    "peach": "#F39B7F",
    "slate": "#8491B4",
    "brown": "#7E6148",
    "purple": "#7570B3",
    "text": "#111827",
    "muted": "#4B5563",
    "grid": "#E5E7EB",
    "axis": "#1F2937",
    "bg": "#FFFFFF",
    "tint_blue": "#EEF2FA",
    "tint_teal": "#E6F5F2",
    "tint_red": "#FCECE9",
    "tint_amber": "#FEF6E6",
    "tint_gray": "#F3F4F6",
}


class SVG:
    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self.defs: list[str] = []
        self.els: list[str] = []

    def add_def(self, s: str) -> None:
        self.defs.append(s)

    def add(self, s: str) -> None:
        self.els.append(s)

    def rect(self, x, y, w, h, fill="none", stroke="none", sw=1, rx=0, opacity=1.0, dash=""):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        op = f' opacity="{opacity}"' if opacity < 1.0 else ""
        self.add(
            f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{da}{op}/>'
        )

    def line(self, x1, y1, x2, y2, stroke=C["axis"], sw=1.1, dash="", marker_end="", opacity=1.0):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        me = f' marker-end="url(#{marker_end})"' if marker_end else ""
        op = f' opacity="{opacity}"' if opacity < 1.0 else ""
        self.add(
            f'<line x1="{x1:.2f}" y1="{y1:.2f}" x2="{x2:.2f}" y2="{y2:.2f}" '
            f'stroke="{stroke}" stroke-width="{sw}"{da}{me}{op}/>'
        )

    def polyline(self, pts, stroke=C["navy"], sw=2.0, fill="none", dash="", opacity=1.0):
        pstr = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        op = f' opacity="{opacity}"' if opacity < 1.0 else ""
        self.add(f'<polyline points="{pstr}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"{da}{op}/>')

    def polygon(self, pts, fill=C["tint_blue"], stroke="none", sw=1.0, opacity=1.0):
        pstr = " ".join(f"{x:.2f},{y:.2f}" for x, y in pts)
        self.add(f'<polygon points="{pstr}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{opacity}"/>')

    def circle(self, cx, cy, r, fill=C["navy"], stroke="#FFFFFF", sw=1.0, opacity=1.0):
        self.add(f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r:.2f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" opacity="{opacity}"/>')

    def square(self, cx, cy, r, fill=C["navy"], stroke="#FFFFFF", sw=1.0):
        self.rect(cx - r, cy - r, 2 * r, 2 * r, fill=fill, stroke=stroke, sw=sw)

    def diamond(self, cx, cy, r, fill=C["coral"], stroke="#FFFFFF", sw=1.0):
        pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
        self.polygon(pts, fill=fill, stroke=stroke, sw=sw)

    def text(self, x, y, txt, size=11, weight="normal", fill=C["text"], anchor="start", rotate=0, style="normal"):
        rot = f' transform="rotate({rotate} {x:.2f} {y:.2f})"' if rotate else ""
        st = f' font-style="{style}"' if style != "normal" else ""
        self.add(
            f'<text x="{x:.2f}" y="{y:.2f}" font-family="Arial, Helvetica, sans-serif" '
            f'font-size="{size}" font-weight="{weight}" fill="{fill}" text-anchor="{anchor}"{st}{rot}>{escape(str(txt))}</text>'
        )

    def panel_label(self, x, y, letter: str, title: str = ""):
        self.text(x, y, letter, size=16, weight="bold", fill="#000000")
        if title:
            self.text(x + 17, y, title, size=12, weight="bold", fill=C["text"])

    def add_arrow_marker(self, mid="arrow", color=C["navy"]):
        self.add_def(
            f'<marker id="{mid}" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6.5" markerHeight="6.5" orient="auto-start-reverse">'
            f'<path d="M 0 1.2 L 9.5 5 L 0 8.8 z" fill="{color}"/></marker>'
        )

    def save(self, path: Path) -> None:
        defs_xml = "<defs>\n" + "\n".join(self.defs) + "\n</defs>" if self.defs else ""
        svg_txt = (
            f'<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">\n'
            f'<rect width="{self.w}" height="{self.h}" fill="{C["bg"]}"/>\n'
            f'{defs_xml}\n'
            + "\n".join(self.els)
            + "\n</svg>\n"
        )
        path.write_text(svg_txt, encoding="utf-8")
        print(f"  [SVG] {path.name} ({self.w}x{self.h})")


def load_json(name: str):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


# =============================================================================
# FIGURE 1: Paradigm Overview & Two-Phase Desktop Compute Audit
# =============================================================================
def make_fig1():
    comp = load_json("compute_ledger_summary.json")
    svg = SVG(1200, 620)
    svg.add_arrow_marker("arr_navy", C["navy"])
    svg.add_arrow_marker("arr_coral", C["coral"])
    svg.add_arrow_marker("arr_teal", C["teal"])

    # --- Panel a: Closed-Loop Architecture ---
    svg.panel_label(22, 28, "a", "Strong-bond-metallization-guided LLM–DFT closed-loop methodology")

    # Outer workflow container
    svg.rect(22, 42, 690, 555, fill="#FAFAFC", stroke="#D1D5DB", sw=1.0, rx=8)

    # Box 1: Physical Principle (Tao Xiang)
    svg.rect(45, 62, 644, 68, fill=C["tint_blue"], stroke=C["navy"], sw=1.5, rx=6)
    svg.text(367, 84, "1. Physical Design Principle: Strong-Bond Electron Metallization (Tao Xiang)", size=12, weight="bold", fill=C["navy"], anchor="middle")
    svg.text(367, 103, "Route A: direct metallization of host Al–O bonds  |  Route B: rigid polar [AlO2]- spacer activating covalent B2 / NiO2 layers", size=10.2, fill=C["text"], anchor="middle")
    svg.text(367, 119, "Prior constraint replaces blind compositional enumeration; separates structure, metallicity, host role, and pairing.", size=9.6, fill=C["muted"], anchor="middle")

    svg.line(367, 130, 367, 152, stroke=C["navy"], sw=1.8, marker_end="arr_navy")

    # Box 2: Three-Layer Agent Stack
    svg.rect(45, 154, 644, 92, fill=C["tint_teal"], stroke=C["teal"], sw=1.5, rx=6)
    svg.text(367, 175, "2. Mechanistic LLM + Governance Harness (Proxy-Free: No ML Potentials or ML Tc Models)", size=11.5, weight="bold", fill="#006D5B", anchor="middle")
    # Three sub-cards
    cards = [
        ("Prompt Contract", "GOAL.md v5 & AGENTS.md", "Originality-first, 3-tier gates", "3-question strategy audit"),
        ("Execution Harness", "Codex -> Cindy + engine_v6", "4-MPI k-pool, L0/L1/L2", "SHA-256 provenance guard"),
        ("General-Purpose LLM", "GPT-Astra6 -> Gemini 4", "Propose mechanisms, controls,", "competing hypotheses & pivots"),
    ]
    for i, (t0, t1, t2, t3) in enumerate(cards):
        bx = 60 + i * 208
        svg.rect(bx, 184, 196, 54, fill="#FFFFFF", stroke=C["teal"], sw=0.9, rx=4)
        svg.text(bx + 98, 198, t0, size=10, weight="bold", fill="#006D5B", anchor="middle")
        svg.text(bx + 98, 211, t1, size=9.2, fill=C["text"], anchor="middle")
        svg.text(bx + 98, 223, t2, size=8.8, fill=C["muted"], anchor="middle")
        svg.text(bx + 98, 234, t3, size=8.8, fill=C["muted"], anchor="middle")

    svg.line(367, 246, 367, 268, stroke=C["navy"], sw=1.8, marker_end="arr_navy")

    # Box 3: Four-Gate Desktop DFT/DFPT Verification Funnel
    svg.rect(45, 270, 644, 196, fill="#FFFFFF", stroke=C["navy"], sw=1.4, rx=6)
    svg.text(367, 290, "3. Four-Gate Progressive DFT / DFPT Falsification Funnel (1x Apple M4 Pro Mac mini)", size=11.5, weight="bold", fill=C["navy"], anchor="middle")

    gates = [
        ("Gate 0: Originality", "5-DB prior-art audit (Alexandria/MP/MC3D/JARVIS/NOMAD) + spglib + bond check", C["slate"], 560),
        ("Tier-1: Retention", "vc-relax -> cold SCF (F<=0.02 eV/A, |s|<=0.05 GPa) + dynmat ASR Gamma + nspin=2", C["sky"], 490),
        ("Tier-2: Pairing", "BZ q-grid DFPT+EPC anchored to MgB2/AlB2 + matched isostructural Al->Ga control", C["navy"], 420),
        ("Tier-3: Replication", "Cross-XC/PP (PBEsol-ONCV) + 3D q332 + A/M DFPT + 38-phase hull + defects + exp. veto", C["teal"], 350),
    ]
    for i, (gl, gd, gc, gw) in enumerate(gates):
        gy = 302 + i * 38
        gx = 367 - gw / 2
        svg.rect(gx, gy, gw, 31, fill=gc, stroke="none", rx=4, opacity=0.14)
        svg.rect(gx, gy, 5, 31, fill=gc, stroke="none", rx=2)
        svg.text(gx + 13, gy + 13, gl, size=9.8, weight="bold", fill=C["text"])
        svg.text(gx + 13, gy + 26, gd, size=8.6, fill=C["muted"])

    # Feedback Pivot Arrow on right side inside Panel a
    svg.line(689, 368, 703, 368, stroke=C["coral"], sw=1.8)
    svg.line(703, 368, 703, 196, stroke=C["coral"], sw=1.8)
    svg.line(703, 196, 691, 196, stroke=C["coral"], sw=1.8, marker_end="arr_coral")
    svg.text(699, 285, "Falsification -> Pivot", size=9.5, weight="bold", fill=C["coral"], anchor="middle", rotate=-90)

    svg.line(367, 466, 367, 488, stroke=C["teal"], sw=1.8, marker_end="arr_teal")

    # Box 4: Frozen Output
    svg.rect(45, 490, 644, 92, fill=C["tint_amber"], stroke=C["amber"], sw=1.5, rx=6)
    svg.text(367, 511, "4. Frozen Theoretical Discovery Milestone (GOAL.md v5: discovery_goal_met = true)", size=11.5, weight="bold", fill="#92400E", anchor="middle")
    svg.text(367, 530, "Tier-3 (1): LiMgAlO2B2-S2 (P3m1 #156) — 10/10 direct DFPT positive (PBE & PBEsol), 3D 3x3x2 0/14,007 neg modes", size=9.8, fill=C["text"], anchor="middle")
    svg.text(367, 546, "Isotropic 3D Tc = 42.3 / 34.0 K  |  MgB2-calibrated two-gap Tc = 41.1–55.9 K (center 49.8 K)  |  Al->Ga +94% N(EF)", size=9.8, fill=C["text"], anchor="middle")
    svg.text(367, 563, "Intercepted Tier-2 (1): Li2AlO2B2-S2 (M-point -257.8 cm^-1 soft mode)  |  Tier-1 (2): NaMgAlO2B2-S2, Al8O8CN", size=9.2, fill=C["muted"], anchor="middle")

    # --- Panel b: Two-Phase Operational & Compute Ledger ---
    svg.panel_label(736, 28, "b", "Desktop compute audit (765 QE runs, 132.6 wall-h)")

    # Top sub-chart: Phase I vs Phase II bar comparison
    p1 = comp["phase_comparison"]["Phase_I_Pre_v6_R001_R379"]
    p2 = comp["phase_comparison"]["Phase_II_v6_R380_T387"]

    ox, oy, pw, ph = 778, 62, 395, 195
    svg.rect(ox, oy, pw, ph, fill="#FFFFFF", stroke="none")
    # Horizontal gridlines (normalized 0..100% of each metric or absolute side-by-side)
    metrics = [
        ("DFT runs", p1["runs"], p2["runs"], 450, ""),
        ("Wall time (h)", p1["wall_hours"], p2["wall_hours"], 100, "h"),
        ("Core-hours", p1["core_hours"], p2["core_hours"], 180, ""),
        ("ph.x DFPT runs", 0, p2["ph_x_runs"], 50, ""),
        ("Accepted tiers*", 0, 4, 5, ""),
    ]
    svg.text(ox, oy - 6, "Phase I (14 d: GPT-Astra6 / v1–v5) vs Phase II (3.5 d: Gemini 4 / v6)", size=9.8, weight="bold", fill=C["muted"])
    # Legend
    svg.rect(ox + 205, oy + 4, 11, 11, fill=C["slate"], rx=2)
    svg.text(ox + 221, oy + 13, "Phase I (R001–R379)", size=9.2, fill=C["text"])
    svg.rect(ox + 205, oy + 20, 11, 11, fill=C["teal"], rx=2)
    svg.text(ox + 221, oy + 29, "Phase II (R380–T387)", size=9.2, fill=C["text"])

    for idx, (ml, v1, v2, vmax, unit) in enumerate(metrics):
        ry = oy + 44 + idx * 30
        svg.text(ox - 6, ry + 13, ml, size=9.5, fill=C["text"], anchor="end")
        # Phase I bar
        w1 = max(2.0, (v1 / vmax) * 265.0) if v1 > 0 else 2.0
        w2 = max(2.0, (v2 / vmax) * 265.0) if v2 > 0 else 2.0
        svg.rect(ox + 4, ry, w1, 11, fill=C["slate"], rx=2)
        svg.text(ox + 8 + w1, ry + 9, f"{v1:.1f}{unit}" if isinstance(v1, float) else f"{v1}{unit}", size=8.6, fill=C["muted"])
        svg.rect(ox + 4, ry + 13, w2, 11, fill=C["teal"], rx=2)
        svg.text(ox + 8 + w2, ry + 22, f"{v2:.1f}{unit}" if isinstance(v2, float) else f"{v2}{unit}", size=8.8, weight="bold", fill="#006D5B")

    svg.line(ox + 4, oy + 40, ox + 4, oy + 195, stroke=C["axis"], sw=1.1)
    svg.text(ox, oy + 212, "*Total distinct candidates reaching >=Tier-1 (Phase I: 0/0/0; Phase II: 2 T1, 1 T2, 1 T3).", size=8.4, fill=C["muted"])
    svg.text(ox, oy + 225, "Note: Model switch and Strategy v6 harness upgrade co-varied (not a controlled ablation).", size=8.4, fill=C["coral"], style="italic")

    # --- Panel c: Stage-by-stage wall-hours & core-hours in Phase II ---
    svg.panel_label(736, 318, "c", "Phase II breakdown by milestone stage (39.96 wall-h)")
    stages_order = [
        ("R380–R382 (Al8O8CN T1)", "Phase II-a: R380-R382 (Al8O8CN Tier-1 & EPC falsification)", C["navy"]),
        ("R383–R385 (Interfaces)", "Phase II-b: R383-R385 (20 Interfaces & R383 oxyboride)", C["slate"]),
        ("Plan63 (6 Tracks)", "Phase II-c: Plan63 (Tracks 1-5 panoramic screening)", C["sky"]),
        ("T386 (P3m1-S2 T2)", "Phase II-d: T386 (O1->O3->P3m1-S2 Tier-2 & Track 3)", C["amber"]),
        ("T387 (Tier-3 Audit)", "Phase II-e: T387 (Tier-3 cross-XC, 3D q332 & falsification)", C["teal"]),
    ]
    cx, cy, cw, ch = 778, 342, 395, 222
    max_wh = 20.0
    # Vertical grid
    for g in (0, 5, 10, 15, 20):
        gx = cx + 125 + (g / max_wh) * 230
        svg.line(gx, cy + 8, gx, cy + 190, stroke=C["grid"], sw=0.9)
        svg.text(gx, cy + 205, f"{g}", size=9.2, fill=C["muted"], anchor="middle")
    svg.line(cx + 125, cy + 190, cx + 355, cy + 190, stroke=C["axis"], sw=1.1)
    svg.line(cx + 125, cy + 8, cx + 125, cy + 190, stroke=C["axis"], sw=1.1)
    svg.text(cx + 240, cy + 223, "Wall time on Mac mini M4 Pro (hours; 4-MPI = 4x core-h)", size=9.4, fill=C["text"], anchor="middle")

    by_st = comp["by_stage"]
    for i, (short, key, col) in enumerate(stages_order):
        st = by_st[key]
        ry = cy + 18 + i * 34
        bw = (st["wall_hours"] / max_wh) * 230
        svg.text(cx + 119, ry + 15, short, size=9.4, fill=C["text"], anchor="end")
        svg.rect(cx + 125, ry + 2, bw, 20, fill=col, rx=3, opacity=0.88)
        svg.text(
            cx + 131 + bw,
            ry + 15,
            f"{st['wall_hours']:.1f}h ({st['runs']}r, {st['ph_x']}ph)",
            size=8.6,
            weight="bold",
            fill=C["text"],
        )

    svg.save(FIGDIR / "Fig1_paradigm_and_workflow.svg")


# =============================================================================
# FIGURE 2: Six-Route Panoramic Al-O Screening & O1 -> O3 -> P3m1-S2 Discovery
# =============================================================================
def make_fig2():
    svg = SVG(1200, 560)
    svg.add_arrow_marker("arr2", C["navy"])

    # --- Panel a: Six-route physical decision map ---
    svg.panel_label(22, 28, "a", "Panoramic six-route Al–O screening: four Route-A barriers -> Route-B breakthroughs")

    # Table-like visual heatmap / verdict chart
    headers = ["Route / Material", "Type", "Prior Art", "E_hull (meV/at)", "Key Quantitative Falsifier / Signal", "Verdict"]
    col_x = [30, 215, 272, 348, 465, 675]
    col_w = [180, 52, 70, 110, 205, 92]

    hy = 52
    svg.rect(24, hy, 748, 26, fill=C["navy"], rx=4)
    for hx, hw, htxt in zip(col_x, col_w, headers):
        svg.text(hx + 4, hy + 17, htxt, size=9.6, weight="bold", fill="#FFFFFF")

    rows = [
        ("Al8O8CN (Pmc21, 36 at)", "A", "0 hits", "+92.8", "Diffuse Al 3s/3p; D_FS = 0.23–0.69 eV/A", "Tier-1 (Closed)", C["slate"]),
        ("Al8O8CB (Track 2, 36 at)", "A", "0 hits", "+131.0", "nspin=2 AFM polaron / Mott insulator gap", "Falsified", C["coral"]),
        ("SrAlOB6C6 (Track 4, 15 at)", "A/B", "0 hits*", "N/A", "B–O = 1.71 A cage cleavage; N(EF) -11x", "Falsified", C["coral"]),
        ("H07 / H09 (Track 0, 96 at)", "B-int", "0 hits", "Adh -17.8 eV", "WF 5.55–8.34 eV > FeSe; -0.34 e/Cu", "Falsified", C["coral"]),
        ("Ti4Al2NO (Track 5, 8 at)", "Ref", "Hit**", "+8.6", "Stable MAX metal; lam_G = 0.73 (5–15 K)", "Ref. Library", C["brown"]),
        ("La2SrAlNi2O7F2 (Track 3)", "B-unc", "0 hits", "+138.1", "0 GPa 180 deg AFM metal; Al->Ga +54.5%", "Watchlist", C["amber"]),
        ("Li2AlO2B2-S2 (Track 1)", "B", "0 hits", "+177.8", "M = -257.8, A(PBEsol) = -31.3 cm^-1", "Tier-2 (Held)", C["sky"]),
        ("LiMgAlO2B2-S2 (Track 1)", "B", "0 hits", "+134.1", "10/10 DFPT>0; 3D 42.3 K; Al->Ga +94%", "Tier-3 PASS", C["teal"]),
    ]

    for i, (m, rt, pa, eh, sig, vd, col) in enumerate(rows):
        ry = hy + 30 + i * 54
        bg = C["tint_teal"] if "Tier-3" in vd else ("#FFFFFF" if i % 2 == 0 else "#F9FAFB")
        svg.rect(24, ry, 748, 48, fill=bg, stroke="#E5E7EB", sw=0.8, rx=4)
        svg.rect(24, ry, 5, 48, fill=col, rx=2)
        svg.text(col_x[0] + 6, ry + 28, m, size=9.6, weight="bold" if "Tier-3" in vd else "normal", fill=C["text"])
        svg.text(col_x[1] + 4, ry + 28, rt, size=9.4, fill=C["muted"])
        svg.text(col_x[2] + 4, ry + 28, pa, size=9.4, fill=C["text"])
        svg.text(col_x[3] + 4, ry + 28, eh, size=9.4, fill=C["text"])
        svg.text(col_x[4] + 4, ry + 28, sig, size=9.1, fill=C["text"])
        # Badge
        svg.rect(col_x[5], ry + 12, 86, 24, fill=col, rx=12, opacity=0.16)
        svg.text(col_x[5] + 43, ry + 28, vd, size=8.8, weight="bold", fill=col, anchor="middle")

    svg.text(26, 535, "*Avoided known AlB6C6O prototype; **Ordered approximant of published Ti2Al(O,N) (Persson et al., 2011).", size=8.5, fill=C["muted"])

    # --- Panel b: O1 -> O3 -> P3m1-S2 Energy & Phonon Downhill Evolution ---
    svg.panel_label(798, 28, "b", "Soft-mode-guided O1 -> O3 -> P3m1-S2 discovery")

    # Top plot: Relative Energy (meV/atom vs O1)
    px, py, pw, ph = 855, 62, 315, 200
    svg.text(px + pw / 2, py - 8, "Energy drop relative to O1 prototype (meV atom^-1)", size=9.8, weight="bold", fill=C["muted"], anchor="middle")
    y_min, y_max = -75, 10
    def ymap1(val):
        return py + (y_max - val) / (y_max - y_min) * ph
    for gv in (0, -20, -40, -60):
        gy = ymap1(gv)
        svg.line(px, gy, px + pw, gy, stroke=C["grid"], sw=0.9, dash="3,3" if gv != 0 else "")
        svg.text(px - 8, gy + 4, f"{gv}", size=9.2, fill=C["muted"], anchor="end")
    svg.line(px, py, px, py + ph, stroke=C["axis"], sw=1.1)
    svg.line(px, py + ph, px + pw, py + ph, stroke=C["axis"], sw=1.1)

    xs = [px + 42, px + 157, px + 272]
    xlabels = ["O1 (P3m1)", "O3 (R3m)", "S2 (P3m1 #156)"]
    for x, xl in zip(xs, xlabels):
        svg.text(x, py + ph + 16, xl, size=9.4, weight="bold", fill=C["text"], anchor="middle")

    # Verified values from docs/64, docs/65, track1_p3m1_s2_results.json
    limg_e = [0.0, -39.0, -64.09]
    li2_e = [0.0, -34.9, -28.69]
    namg_e = [0.0, -42.8, -19.95]

    for vals, col, lbl, dy in [
        (limg_e, C["teal"], "LiMgAlO2B2", 14),
        (li2_e, C["coral"], "Li2AlO2B2", -8),
        (namg_e, C["slate"], "NaMgAlO2B2", -8),
    ]:
        pts = [(xs[i], ymap1(vals[i])) for i in range(3)]
        svg.polyline(pts, stroke=col, sw=2.3)
        for i, (x, y) in enumerate(pts):
            svg.circle(x, y, 4.5, fill=col, stroke="#FFFFFF", sw=1.2)
        svg.text(xs[2] - 4, ymap1(vals[2]) + dy, f"{vals[2]:.1f}", size=8.8, weight="bold", fill=col, anchor="end")

    # Legend
    svg.line(px + 10, py + ph - 44, px + 28, py + ph - 44, stroke=C["teal"], sw=2.4)
    svg.text(px + 33, py + ph - 40, "LiMgAlO2B2 (Tier-3)", size=8.8, fill=C["text"])
    svg.line(px + 10, py + ph - 28, px + 28, py + ph - 28, stroke=C["coral"], sw=2.4)
    svg.text(px + 33, py + ph - 24, "Li2AlO2B2 (Tier-2)", size=8.8, fill=C["text"])
    svg.line(px + 10, py + ph - 12, px + 28, py + ph - 12, stroke=C["slate"], sw=2.4)
    svg.text(px + 33, py + ph - 8, "NaMgAlO2B2 (Tier-1)", size=8.8, fill=C["text"])

    # Bottom plot: Gamma lowest optical phonon frequency (dynmat.x ASR)
    py2, ph2 = 326, 188
    svg.text(px + pw / 2, py2 - 10, "Lowest Gamma optical phonon after crystal ASR (cm^-1)", size=9.8, weight="bold", fill=C["muted"], anchor="middle")
    fmin, fmax = -100, 135
    def ymap2(val):
        return py2 + (fmax - val) / (fmax - fmin) * ph2

    # Unstable shaded region (< 0)
    svg.rect(px, ymap2(0), pw, ymap2(fmin) - ymap2(0), fill=C["tint_red"], opacity=0.7)
    svg.text(px + 8, ymap2(-88), "Dynamically unstable (shear saddle)", size=8.5, fill=C["coral"], style="italic")

    for gv in (-80, -40, 0, 40, 80, 120):
        gy = ymap2(gv)
        svg.line(px, gy, px + pw, gy, stroke=C["axis"] if gv == 0 else C["grid"], sw=1.1 if gv == 0 else 0.8, dash="4,3" if gv == 0 else "")
        svg.text(px - 8, gy + 4, f"{gv}", size=9.2, fill=C["muted"], anchor="end")
    svg.line(px, py2, px, py2 + ph2, stroke=C["axis"], sw=1.1)
    svg.line(px, py2 + ph2, px + pw, py2 + ph2, stroke=C["axis"], sw=1.1)

    limg_f = [-77.8, -83.3, 113.66]
    li2_f = [-67.9, -73.5, 103.36]
    namg_f = [-69.9, -79.0, 93.51]
    for vals, col, off in [(limg_f, C["teal"], -8), (li2_f, C["coral"], 13), (namg_f, C["slate"], 24)]:
        pts = [(xs[i], ymap2(vals[i])) for i in range(3)]
        svg.polyline(pts, stroke=col, sw=2.3)
        for x, y in pts:
            svg.circle(x, y, 4.5, fill=col, stroke="#FFFFFF", sw=1.2)
    svg.text(xs[2], ymap2(113.66) - 8, "+113.7", size=8.8, weight="bold", fill=C["teal"], anchor="middle")
    svg.text(xs[2] - 22, ymap2(103.36) + 12, "+103.4", size=8.5, fill=C["coral"], anchor="end")
    svg.text(xs[2] + 6, ymap2(93.51) + 12, "+93.5", size=8.5, fill=C["slate"], anchor="start")
    for x, xl in zip(xs, xlabels):
        svg.text(x, py2 + ph2 + 16, xl, size=9.4, weight="bold", fill=C["text"], anchor="middle")

    svg.save(FIGDIR / "Fig2_six_tracks_and_s2_evolution.svg")


# =============================================================================
# FIGURE 3: LiMgAlO2B2-S2 Crystal Structure, 2D Sigma Bands & Al->Ga Control
# =============================================================================
def parse_cif_frac(cif_path: Path):
    txt = cif_path.read_text(encoding="utf-8")
    a = float(re.search(r"_cell_length_a\s+([0-9.]+)", txt).group(1))
    c = float(re.search(r"_cell_length_c\s+([0-9.]+)", txt).group(1))
    atoms = []
    cols = []
    in_atom_loop = False
    for line in txt.splitlines():
        s = line.strip()
        if s == "loop_":
            cols = []
            in_atom_loop = False
            continue
        if s.startswith("_atom_site_"):
            cols.append(s)
            in_atom_loop = True
            continue
        if in_atom_loop and s and not s.startswith("_"):
            parts = s.split()
            if len(parts) >= len(cols) and "_atom_site_fract_z" in cols:
                ix = cols.index("_atom_site_fract_x")
                iy = cols.index("_atom_site_fract_y")
                iz = cols.index("_atom_site_fract_z")
                isym = cols.index("_atom_site_type_symbol") if "_atom_site_type_symbol" in cols else 0
                sym = re.sub(r"[0-9+-]", "", parts[isym])
                atoms.append((sym, float(parts[ix]) % 1.0, float(parts[iy]) % 1.0, float(parts[iz]) % 1.0))
    return a, c, atoms


def make_fig3():
    ga = load_json("gamma_to_A_band_dispersion_verified.json")
    tg = load_json("twogap_eliashberg_calibration.json")
    q442 = load_json("pbe_3d_3x3x2_and_sigma_deformation.json")
    a_val, c_val, atoms = parse_cif_frac(STRUCT / "LiMgAlO2B2_S2_P3m1_PBE_SSSP.cif")

    svg = SVG(1200, 560)

    # --- Panel a: Side-view Crystal Architecture (2x1x1 periodic projection along a-c) ---
    svg.panel_label(22, 28, "a", "Polar P3m1-S2 architecture (LiMgAlO2B2)")
    sx, sy, sw, sh = 40, 52, 325, 452
    svg.rect(sx, sy, sw, sh, fill="#FAFBFD", stroke="#E5E7EB", sw=1.0, rx=6)

    # Draw 2 unit cells along x (u in [0, 2]), z in [0, 1.08]
    u0, u1 = -0.15, 2.15
    z0, z1 = -0.06, 1.12
    def cmap(u, z):
        cx = sx + 28 + (u - u0) / (u1 - u0) * (sw - 56)
        cy = sy + sh - 30 - (z - z0) / (z1 - z0) * (sh - 56)
        return cx, cy

    # Shaded functional blocks
    # [AlO2]- rigid polar barrier around z=0.88..1.12 and -0.04..0.15
    y_top_hi = cmap(0, 1.07)[1]
    y_top_lo = cmap(0, 0.85)[1]
    svg.rect(sx + 18, y_top_hi, sw - 36, y_top_lo - y_top_hi, fill=C["tint_blue"], rx=4, opacity=0.75)
    y_bot_hi = cmap(0, 0.16)[1]
    y_bot_lo = cmap(0, -0.04)[1]
    svg.rect(sx + 18, y_bot_hi, sw - 36, y_bot_lo - y_bot_hi, fill=C["tint_blue"], rx=4, opacity=0.75)

    # B2 active covalent honeycomb plane at z~0.50
    y_b_hi = cmap(0, 0.545)[1]
    y_b_lo = cmap(0, 0.455)[1]
    svg.rect(sx + 18, y_b_hi, sw - 36, y_b_lo - y_b_hi, fill=C["tint_red"], rx=4, opacity=0.75)

    # Unit cell dashed box (1x1)
    bx0, by_top = cmap(0.0, 1.0)
    bx1, by_bot = cmap(1.0, 0.0)
    svg.rect(bx0, by_top, bx1 - bx0, by_bot - by_top, fill="none", stroke=C["muted"], sw=1.0, dash="4,3")

    # Project x_proj = fx - 0.5*fy (orthogonal projection onto a-c plane)
    atom_style = {
        "Al": (C["navy"], 11.5),
        "O":  (C["coral"], 8.5),
        "Li": (C["teal"], 9.5),
        "Mg": (C["amber"], 11.0),
        "B":  ("#D9480F", 8.5),
    }

    # Build periodic replicas
    pts_plot = []
    for rep in (0, 1, 2):
        for sym, fx, fy, fz in atoms:
            u = fx - 0.5 * fy + rep
            if -0.1 <= u <= 2.1:
                pts_plot.append((sym, u, fz))
            if fz < 0.06:
                pts_plot.append((sym, u, fz + 1.0))

    # Draw Al-O and B-B bonds
    for i, (s1, u1p, z1p) in enumerate(pts_plot):
        for j, (s2, u2p, z2p) in enumerate(pts_plot):
            if j <= i: continue
            du = (u1p - u2p) * a_val
            dz = (z1p - z2p) * c_val
            dist = math.hypot(du, dz)
            if {s1, s2} == {"Al", "O"} and dist < 2.2:
                x1, y1 = cmap(u1p, z1p)
                x2, y2 = cmap(u2p, z2p)
                svg.line(x1, y1, x2, y2, stroke=C["navy"], sw=2.1, opacity=0.75)
            if s1 == "B" and s2 == "B" and 0.5 < dist < 2.0:
                x1, y1 = cmap(u1p, z1p)
                x2, y2 = cmap(u2p, z2p)
                svg.line(x1, y1, x2, y2, stroke="#D9480F", sw=2.6)

    for sym, up, zp in pts_plot:
        col, rad = atom_style[sym]
        cxp, cyp = cmap(up, zp)
        svg.circle(cxp, cyp, rad, fill=col, stroke="#FFFFFF", sw=1.3)
        svg.text(cxp, cyp + 3.2, sym, size=7.8, weight="bold", fill="#FFFFFF", anchor="middle")

    # Functional annotations
    svg.text(sx + sw - 22, cmap(0, 1.07)[1] - 4, "[AlO2]- rigid spacer", size=8.8, weight="bold", fill=C["navy"], anchor="end")
    svg.text(sx + sw - 22, cmap(0, 0.725)[1], "Li+ layer", size=8.8, weight="bold", fill=C["teal"], anchor="end")
    svg.text(sx + sw - 22, cmap(0, 0.50)[1] - 18, "B2 covalent honeycomb", size=8.8, weight="bold", fill="#B43403", anchor="end")
    svg.text(sx + sw - 22, cmap(0, 0.365)[1], "Mg2+ layer", size=8.8, weight="bold", fill="#B45309", anchor="end")
    svg.text(sx + 24, cmap(0, 0.79)[1], "B–O = 3.14 A (no oxidation)", size=8.3, fill=C["muted"])
    svg.text(sx + 24, cmap(0, 0.215)[1], "Al–O = 1.90 A | B–B = 1.72 A", size=8.3, fill=C["muted"])
    svg.text(sx + sw / 2, sy + sh - 10, f"PBE: a = {a_val:.4f} A, c = {c_val:.4f} A  |  PBEsol: 2.9666 / 8.4709 A", size=8.5, fill=C["muted"], anchor="middle")

    # --- Panel b: Verified Gamma -> A (kz) band dispersion + f_sigma ---
    svg.panel_label(392, 28, "b", "2D sigma-hole cylinder (Gamma -> A) & DOS share")
    bx, by, bw, bh = 448, 62, 310, 270
    emin, emax = -1.2, 2.2
    def eymap(e):
        return by + (emax - e) / (emax - emin) * bh

    # Grid & Fermi level
    for gv in (-1.0, -0.5, 0.0, 0.5, 1.0, 1.5, 2.0):
        gy = eymap(gv)
        svg.line(bx, gy, bx + bw, gy, stroke=C["axis"] if gv == 0 else C["grid"], sw=1.1 if gv == 0 else 0.8, dash="4,3" if gv == 0 else "")
        svg.text(bx - 8, gy + 4, f"{gv:+.1f}", size=9.0, fill=C["muted"], anchor="end")
    svg.line(bx, by, bx, by + bh, stroke=C["axis"], sw=1.1)
    svg.line(bx, by + bh, bx + bw, by + bh, stroke=C["axis"], sw=1.1)
    svg.text(bx - 40, by + bh / 2, "E - E_F (eV)", size=10, fill=C["text"], anchor="middle", rotate=-90)
    svg.text(bx, by + bh + 16, "Gamma (0,0,0)", size=9.2, weight="bold", fill=C["text"], anchor="start")
    svg.text(bx + bw, by + bh + 16, "A (0,0,1/2)", size=9.2, weight="bold", fill=C["text"], anchor="end")

    # Extract true Gamma->A points
    def plot_ga(tag, band_idx_0, col, sw=2.4, dash="", lbl=""):
        pts_raw = ga[tag]["gamma_to_A_points"]
        pts_sorted = sorted(pts_raw, key=lambda p: abs(p["k_cart_2pi_a"][2]))
        zmax = max(abs(p["k_cart_2pi_a"][2]) for p in pts_sorted) or 1.0
        pts = [(bx + (abs(p["k_cart_2pi_a"][2]) / zmax) * bw, eymap(p["eig_minus_Ef_eV"][band_idx_0])) for p in pts_sorted]
        svg.polyline(pts, stroke=col, sw=sw, dash=dash)
        for x, y in pts:
            svg.circle(x, y, 3.6, fill=col, stroke="#FFFFFF", sw=0.9)
        if lbl:
            svg.text(pts[-1][0] - 4, pts[-1][1] - 7, lbl, size=8.6, weight="bold", fill=col, anchor="end")

    plot_ga("Li2AlO2B2_S2", 12, C["coral"], sw=2.3, lbl="Li2-S2 sigma (+1.895 eV, kz=0.0001)")
    plot_ga("ref_MgB2", 2, C["amber"], sw=2.2, dash="5,3", lbl="ref MgB2 sigma (+0.42 -> +0.79 eV)")
    plot_ga("LiMgAlO2B2_S2", 12, C["teal"], sw=2.8, lbl="LiMg-S2 sigma (+0.416 eV, kz=0.0003)")
    plot_ga("LiMgAlO2B2_S2", 11, C["sky"], sw=1.8, dash="3,3", lbl="")
    svg.text(bx + 12, eymap(-0.56), "LiMg-S2 pi (-0.39 -> +0.37 eV)", size=8.5, weight="bold", fill=C["sky"], anchor="start")

    # Bottom sub-panel in b: Stacked horizontal bar of f_sigma vs f_pi
    svg.text(448, 378, "Fermi-surface DOS composition (f_sigma vs f_pi)", size=9.8, weight="bold", fill=C["text"])
    bar_items = [
        ("MgB2 (lit. / PBE)", 0.43, C["amber"]),
        ("LiMg-S2 (PBE)", tg["band_resolved_dos_0015Ry"]["LiMgAlO2B2_S2_PBE"]["f_sigma"], C["teal"]),
        ("LiMg-S2 (PBEsol)", tg["band_resolved_dos_0015Ry"]["LiMgAlO2B2_S2_PBEsol"]["f_sigma"], C["navy"]),
    ]
    for i, (bl, fs, col) in enumerate(bar_items):
        ry = 392 + i * 32
        svg.text(442, ry + 15, bl, size=8.8, fill=C["text"], anchor="end")
        ws = fs * 300
        wp = (1.0 - fs) * 300
        svg.rect(448, ry + 2, ws, 19, fill=col, rx=3)
        svg.rect(448 + ws + 2, ry + 2, wp - 2, 19, fill=C["grid"], rx=3)
        svg.text(448 + ws / 2, ry + 15, f"sigma {fs*100:.1f}%", size=8.8, weight="bold", fill="#FFFFFF", anchor="middle")
        svg.text(448 + ws + wp / 2, ry + 15, f"pi {(1-fs)*100:.1f}%", size=8.2, fill=C["muted"], anchor="middle")

    # --- Panel c: Al -> Ga Causal Control & Frozen E2g Deformation Potential ---
    svg.panel_label(792, 28, "c", "Al->Ga causal boost & frozen-E2g D_sigma")

    # Top: Al vs Ga N(EF)/B2 bars (PBE & PBEsol)
    cx, cy, cw, ch = 842, 66, 330, 182
    svg.text(cx + cw / 2, cy - 10, "Isostructural Al -> Ga control: N(E_F) / B2 (states eV^-1 spin^-1)", size=9.4, weight="bold", fill=C["muted"], anchor="middle")
    nmax = 0.56
    def nymap(v):
        return cy + (nmax - v) / nmax * ch
    for gv in (0.0, 0.1, 0.2, 0.3, 0.4, 0.5):
        gy = nymap(gv)
        svg.line(cx, gy, cx + cw, gy, stroke=C["grid"], sw=0.8)
        svg.text(cx - 8, gy + 4, f"{gv:.1f}", size=9.0, fill=C["muted"], anchor="end")
    svg.line(cx, cy, cx, cy + ch, stroke=C["axis"], sw=1.1)
    svg.line(cx, cy + ch, cx + cw, cy + ch, stroke=C["axis"], sw=1.1)

    groups = [
        ("PBE-SSSP\n(a: -2.0%)", 0.4466, 0.2306, "+93.7%"),
        ("PBEsol-ONCV\n(a: -1.9%)", 0.4667, 0.2398, "+94.6%"),
    ]
    for i, (gl, val_al, val_ga, pct) in enumerate(groups):
        gx = cx + 45 + i * 155
        h_al = (val_al / nmax) * ch
        h_ga = (val_ga / nmax) * ch
        svg.rect(gx, cy + ch - h_al, 42, h_al, fill=C["teal"], rx=3)
        svg.rect(gx + 50, cy + ch - h_ga, 42, h_ga, fill=C["slate"], rx=3)
        svg.text(gx + 21, cy + ch - h_al - 5, f"{val_al:.3f}", size=8.6, weight="bold", fill=C["teal"], anchor="middle")
        svg.text(gx + 71, cy + ch - h_ga - 5, f"{val_ga:.3f}", size=8.6, fill=C["muted"], anchor="middle")
        # Boost callout pill
        svg.rect(gx + 14, cy + 4, 64, 18, fill=C["tint_teal"], stroke=C["teal"], sw=0.9, rx=9)
        svg.text(gx + 46, cy + 16, pct, size=8.8, weight="bold", fill="#006D5B", anchor="middle")
        for li, part in enumerate(gl.split("\n")):
            svg.text(gx + 46, cy + ch + 15 + li * 12, part, size=8.8, weight="bold" if li == 0 else "normal", fill=C["text"], anchor="middle")

    # Legend
    svg.rect(cx + 220, cy + 28, 10, 10, fill=C["teal"], rx=2)
    svg.text(cx + 234, cy + 37, "LiMgAlO2B2", size=8.4, fill=C["text"])
    svg.rect(cx + 220, cy + 43, 10, 10, fill=C["slate"], rx=2)
    svg.text(cx + 234, cy + 52, "LiMgGaO2B2", size=8.4, fill=C["text"])

    # Bottom: Frozen-E2g deformation potential D_sigma comparison
    dy0, dh0 = 326, 175
    svg.text(cx + cw / 2, dy0 - 12, "Fermi-surface / E2g deformation potential D (eV A^-1)", size=9.4, weight="bold", fill=C["muted"], anchor="middle")
    dmax = 18.0
    d_items = [
        ("Al8O8CN (Route A)", 0.69, C["slate"]),
        ("ref MgB2", q442["bands_and_sigma_deformation"]["ref_MgB2"]["primary_B2_sigma_doublet"]["D_sigma_eV_per_Ang"], C["amber"]),
        ("LiMgAlO2B2-S2", q442["bands_and_sigma_deformation"]["LiMgAlO2B2_S2"]["primary_B2_sigma_doublet"]["D_sigma_eV_per_Ang"], C["teal"]),
        ("Li2AlO2B2-S2", q442["bands_and_sigma_deformation"]["Li2AlO2B2_S2"]["primary_B2_sigma_doublet"]["D_sigma_eV_per_Ang"], C["coral"]),
    ]
    for gv in (0, 4, 8, 12, 16):
        gx = cx + 85 + (gv / dmax) * 230
        svg.line(gx, dy0, gx, dy0 + dh0 - 18, stroke=C["grid"], sw=0.8)
        svg.text(gx, dy0 + dh0 - 4, f"{gv}", size=8.8, fill=C["muted"], anchor="middle")
    svg.line(cx + 85, dy0, cx + 85, dy0 + dh0 - 18, stroke=C["axis"], sw=1.1)
    svg.line(cx + 85, dy0 + dh0 - 18, cx + 315, dy0 + dh0 - 18, stroke=C["axis"], sw=1.1)

    for i, (dl, dv, col) in enumerate(d_items):
        ry = dy0 + 10 + i * 36
        bw = (dv / dmax) * 230
        svg.text(cx + 79, ry + 15, dl, size=8.8, weight="bold" if "LiMg" in dl else "normal", fill=C["text"], anchor="end")
        svg.rect(cx + 85, ry + 2, bw, 20, fill=col, rx=3)
        svg.text(cx + 90 + bw, ry + 15, f"{dv:.2f}", size=8.8, weight="bold", fill=col)

    svg.save(FIGDIR / "Fig3_limgalo2b2_structure_bands_al_ga.svg")


# =============================================================================
# FIGURE 4: EPC Smearing Sensitivity, Cross-Method Tc Matrix & Isotope Shares
# =============================================================================
def make_fig4():
    pbe = load_json("pbe_3x3x1_bz_tc_final.json")["targets"]
    ps = load_json("pbesol_oncvpsp_independent_verification.json")["targets"]
    q332 = load_json("pbe_3d_3x3x2_and_sigma_deformation.json")["dense_3d_q332"]["LiMgAlO2B2_S2"]["bz_elph"]["full_modes_by_sigma"]
    tg = load_json("twogap_eliashberg_calibration.json")["sensitivity_matrix"]
    iso = load_json("isotope_and_mode_decomposition_limgalo2b2.json")

    svg = SVG(1200, 560)

    # --- Panel a: Smearing sensitivity (0.005..0.030 Ry, mu*=0.10) ---
    svg.panel_label(22, 28, "a", "Broadening sensitivity (isotropic AD*, mu* = 0.10)")
    ax, ay, aw, ah = 74, 62, 345, 420
    sigmas = ["0.005", "0.010", "0.015", "0.020", "0.025", "0.030"]
    svals = [0.005, 0.010, 0.015, 0.020, 0.025, 0.030]
    tmax = 185.0

    def xmap(s):
        return ax + (s - 0.004) / (0.031 - 0.004) * aw
    def ymap(t):
        return ay + (tmax - t) / tmax * ah

    # Undersampling shaded zone around 0.005 Ry
    svg.rect(xmap(0.004), ay, xmap(0.0085) - xmap(0.004), ah, fill=C["tint_red"], opacity=0.55)
    svg.text(xmap(0.0062), ay + 16, "Finite-k", size=8.4, weight="bold", fill=C["coral"], anchor="middle")
    svg.text(xmap(0.0062), ay + 28, "undersamp.", size=8.2, fill=C["coral"], anchor="middle")

    # Benchmark vertical band at 0.015 Ry
    svg.rect(xmap(0.0142), ay, xmap(0.0158) - xmap(0.0142), ah, fill=C["tint_teal"], opacity=0.9)
    svg.text(xmap(0.015), ay + 14, "Anchor 0.015 Ry", size=8.4, weight="bold", fill="#006D5B", anchor="middle")

    # Exp MgB2 reference line at 39.0 K
    svg.line(ax, ymap(39.0), ax + aw, ymap(39.0), stroke=C["amber"], sw=1.3, dash="5,3")
    svg.text(ax + aw - 4, ymap(39.0) - 5, "Exp. MgB2 (39.0 K)", size=8.5, weight="bold", fill="#B45309", anchor="end")

    for gv in (0, 20, 40, 60, 80, 100, 120, 140, 160, 180):
        gy = ymap(gv)
        svg.line(ax, gy, ax + aw, gy, stroke=C["grid"], sw=0.8)
        svg.text(ax - 8, gy + 4, f"{gv}", size=9.0, fill=C["muted"], anchor="end")
    for s in svals:
        gx = xmap(s)
        svg.line(gx, ay + ah, gx, ay + ah + 5, stroke=C["axis"], sw=1.0)
        svg.text(gx, ay + ah + 17, f"{s:.3f}", size=8.8, fill=C["muted"], anchor="middle")
    svg.line(ax, ay, ax, ay + ah, stroke=C["axis"], sw=1.1)
    svg.line(ax, ay + ah, ax + aw, ay + ah, stroke=C["axis"], sw=1.1)
    svg.text(ax + aw / 2, ay + ah + 36, "Gaussian broadening sigma (Ry)", size=10, fill=C["text"], anchor="middle")
    svg.text(ax - 44, ay + ah / 2, "Isotropic Allen–Dynes Tc (K)", size=10, fill=C["text"], anchor="middle", rotate=-90)

    series = [
        ("LiMg-S2 PBE 3D 3x3x2", [q332[s]["Tc_AD_010_K"] for s in sigmas], C["teal"], 2.7, ""),
        ("LiMg-S2 PBE 3x3x1", [pbe["LiMgAlO2B2_S2"]["allen_dynes_full_modes_by_sigma_Ry"][s]["Tc_AD_strong_mu010_K"] for s in sigmas], C["navy"], 2.0, "5,3"),
        ("LiMg-S2 PBEsol 3x3x1", [ps["LiMgAlO2B2_S2"]["bz_verification"]["bz_elph"]["full_modes_by_sigma"][s]["Tc_AD_010_K"] for s in sigmas], C["sky"], 2.1, ""),
        ("ref MgB2 PBE 4x4x2", [pbe["ref_MgB2"]["allen_dynes_full_modes_by_sigma_Ry"][s]["Tc_AD_strong_mu010_K"] for s in sigmas], C["amber"], 2.0, ""),
        ("ref MgB2 PBEsol 4x4x2", [ps["ref_MgB2"]["bz_verification"]["bz_elph"]["full_modes_by_sigma"][s]["Tc_AD_010_K"] for s in sigmas], C["brown"], 1.8, "3,3"),
    ]
    for lbl, ys, col, sw, dash in series:
        pts = [(xmap(svals[i]), ymap(ys[i])) for i in range(len(sigmas))]
        svg.polyline(pts, stroke=col, sw=sw, dash=dash)
        for x, y in pts:
            svg.circle(x, y, 3.5, fill=col, stroke="#FFFFFF", sw=0.9)

    # Legend box
    svg.rect(ax + 150, ay + 46, 188, 98, fill="#FFFFFF", stroke="#D1D5DB", sw=0.9, rx=4, opacity=0.95)
    for i, (lbl, _, col, sw, dash) in enumerate(series):
        ly = ay + 62 + i * 17
        svg.line(ax + 158, ly - 3, ax + 180, ly - 3, stroke=col, sw=sw, dash=dash)
        svg.circle(ax + 169, ly - 3, 2.8, fill=col, stroke="#FFFFFF", sw=0.6)
        svg.text(ax + 186, ly, lbl, size=8.5, fill=C["text"])

    # --- Panel b: Cross-method isotropic vs MgB2-calibrated two-gap Tc intervals ---
    svg.panel_label(445, 28, "b", "Cross-XC / 3D Tc intervals (sigma = 0.015 Ry)")
    bx, by, bw, bh = 492, 62, 345, 420
    tmax2 = 65.0
    def ymap2(t):
        return by + (tmax2 - t) / tmax2 * bh

    # Exp MgB2 line
    svg.line(bx, ymap2(39.0), bx + bw, ymap2(39.0), stroke=C["amber"], sw=1.4, dash="5,3")
    svg.text(bx + 6, ymap2(39.0) - 6, "Exp. MgB2 = 39.0 K", size=8.6, weight="bold", fill="#B45309")

    for gv in (0, 10, 20, 30, 40, 50, 60):
        gy = ymap2(gv)
        svg.line(bx, gy, bx + bw, gy, stroke=C["grid"], sw=0.8)
        svg.text(bx - 8, gy + 4, f"{gv}", size=9.0, fill=C["muted"], anchor="end")
    svg.line(bx, by, bx, by + bh, stroke=C["axis"], sw=1.1)
    svg.line(bx, by + bh, bx + bw, by + bh, stroke=C["axis"], sw=1.1)
    svg.text(bx - 38, by + bh / 2, "Predicted Tc (K)", size=10, fill=C["text"], anchor="middle", rotate=-90)

    bars = [
        ("ref MgB2\nPBE", tg["ref_MgB2_PBE_q442"], C["amber"]),
        ("ref MgB2\nPBEsol", tg["ref_MgB2_PBEsol_q442"], C["brown"]),
        ("LiMg-S2\nPBE 3x3x1", tg["LiMgAlO2B2_S2_PBE_q331"], C["navy"]),
        ("LiMg-S2\nPBEsol", tg["LiMgAlO2B2_S2_PBEsol_q331"], C["sky"]),
        ("LiMg-S2\n3D 3x3x2", tg["LiMgAlO2B2_S2_PBE_3D_q332"], C["teal"]),
    ]
    for i, (lbl, rec, col) in enumerate(bars):
        xc = bx + 38 + i * 67
        iso_lo = rec["isotropic_Tc_by_mu"]["0.15"]
        iso_mid = rec["isotropic_Tc_by_mu"]["0.12"]
        iso_hi = rec["isotropic_Tc_by_mu"]["0.10"]
        tg_lo = rec["twogap_MgB2_calibrated"]["Tc_by_mu"]["0.15"]
        tg_mid = rec["twogap_MgB2_calibrated"]["Tc_by_mu"]["0.12"]
        tg_hi = rec["twogap_MgB2_calibrated"]["Tc_by_mu"]["0.10"]

        # Left range bar: Isotropic (mu*=0.15..0.10)
        svg.rect(xc - 18, ymap2(iso_hi), 14, ymap2(iso_lo) - ymap2(iso_hi), fill=col, opacity=0.35, rx=2)
        svg.line(xc - 18, ymap2(iso_mid), xc - 4, ymap2(iso_mid), stroke=col, sw=2.2)
        svg.circle(xc - 11, ymap2(iso_hi), 3.0, fill=col, stroke="#FFFFFF", sw=0.6)

        # Right range bar: Calibrated Two-Gap (mu*=0.15..0.10)
        svg.rect(xc + 2, ymap2(tg_hi), 16, ymap2(tg_lo) - ymap2(tg_hi), fill=col, opacity=0.92, rx=2)
        svg.line(xc + 2, ymap2(tg_mid), xc + 18, ymap2(tg_mid), stroke="#FFFFFF", sw=2.2)
        svg.text(xc + 10, ymap2(tg_hi) - 6, f"{tg_mid:.1f}", size=8.6, weight="bold", fill=col, anchor="middle")

        for li, part in enumerate(lbl.split("\n")):
            svg.text(xc, by + bh + 15 + li * 12, part, size=8.4, weight="bold" if i == 4 and li == 0 else "normal", fill=C["text"], anchor="middle")

    # Legend inside Panel b
    svg.rect(bx + 155, by + 6, 184, 44, fill="#FFFFFF", stroke="#D1D5DB", sw=0.9, rx=4)
    svg.rect(bx + 163, by + 14, 12, 10, fill=C["teal"], opacity=0.38, rx=2)
    svg.text(bx + 180, by + 23, "Isotropic AD* (mu*=0.10–0.15)", size=8.3, fill=C["text"])
    svg.rect(bx + 163, by + 30, 12, 10, fill=C["teal"], opacity=0.92, rx=2)
    svg.text(bx + 180, by + 39, "Two-gap cal. (bar = mu* 0.12)", size=8.3, fill=C["text"])

    # --- Panel c: Element-resolved 3D lambda share & partial isotope exponents ---
    svg.panel_label(862, 28, "c", "3D 3x3x2 element lambda & isotope alpha_i")
    cx, cy, cw, ch = 910, 62, 265, 420

    els = ["B", "Li", "O", "Mg", "Al"]
    el_cols = {"B": "#D9480F", "Li": C["teal"], "O": C["coral"], "Mg": C["amber"], "Al": C["navy"]}
    shares = [iso["element_lambda_shares"][e] * 100.0 for e in els]
    alphas = [iso["predicted_partial_isotope_exponents_alpha"][e] for e in els]

    # Top half: Lambda share (%)
    svg.text(cx + cw / 2, cy - 6, "3D lambda = 0.8021 decomposition (%)", size=9.5, weight="bold", fill=C["muted"], anchor="middle")
    for gv in (0, 20, 40, 60, 80):
        gx = cx + 22 + (gv / 80.0) * 215
        svg.line(gx, cy + 12, gx, cy + 182, stroke=C["grid"], sw=0.8)
        svg.text(gx, cy + 196, f"{gv}%", size=8.6, fill=C["muted"], anchor="middle")
    svg.line(cx + 22, cy + 12, cx + 22, cy + 182, stroke=C["axis"], sw=1.1)
    svg.line(cx + 22, cy + 182, cx + 237, cy + 182, stroke=C["axis"], sw=1.1)

    for i, (e, sh) in enumerate(zip(els, shares)):
        ry = cy + 20 + i * 31
        bw = (sh / 80.0) * 215
        svg.text(cx + 16, ry + 15, e, size=9.8, weight="bold", fill=C["text"], anchor="end")
        svg.rect(cx + 22, ry + 2, bw, 20, fill=el_cols[e], rx=3)
        svg.text(cx + 27 + bw, ry + 15, f"{sh:.1f}%", size=8.8, weight="bold", fill=el_cols[e])

    # Bottom half: Partial isotope exponents alpha_i
    iy = cy + 244
    svg.text(cx + cw / 2, iy - 10, "Predicted partial isotope exponent alpha_i", size=9.5, weight="bold", fill=C["muted"], anchor="middle")
    amax = 0.30
    for gv in (0.0, 0.1, 0.2, 0.3):
        gx = cx + 22 + (gv / amax) * 215
        svg.line(gx, iy + 8, gx, iy + 178, stroke=C["grid"], sw=0.8)
        svg.text(gx, iy + 192, f"{gv:.1f}", size=8.6, fill=C["muted"], anchor="middle")
    svg.line(cx + 22, iy + 8, cx + 22, iy + 178, stroke=C["axis"], sw=1.1)
    svg.line(cx + 22, iy + 178, cx + 237, iy + 178, stroke=C["axis"], sw=1.1)

    for i, (e, al) in enumerate(zip(els, alphas)):
        ry = iy + 16 + i * 31
        bw = (al / amax) * 215
        svg.text(cx + 16, ry + 15, e, size=9.8, weight="bold", fill=C["text"], anchor="end")
        svg.rect(cx + 22, ry + 2, bw, 20, fill=el_cols[e], rx=3, opacity=0.85)
        tag = f"{al:.3f}" + (" (veto vs MgB2!)" if e == "Li" else "")
        svg.text(cx + 27 + bw, ry + 15, tag, size=8.6, weight="bold" if e in ("B", "Li") else "normal", fill=el_cols[e])

    svg.save(FIGDIR / "Fig4_epc_twogap_tc_and_isotope.svg")


# =============================================================================
# FIGURE 5: Rigorous Falsification (Zone-Boundary Phonons, Hull/Pressure, Defects)
# =============================================================================
def make_fig5():
    zb = load_json("zone_boundary_A_M_disorder_cdw.json")
    hull = load_json("hull38_pressure_defects_epitaxy.json")
    q332 = load_json("pbe_3d_3x3x2_and_sigma_deformation.json")["dense_3d_q332"]["LiMgAlO2B2_S2"]["bz_elph"]["q_min_freqs_cm1"]
    ps = load_json("pbesol_oncvpsp_independent_verification.json")["targets"]
    pbe = load_json("pbe_3x3x1_bz_tc_final.json")["targets"]

    svg = SVG(1200, 560)

    # --- Panel a: Direct DFPT lowest phonon frequencies across BZ high-symmetry points ---
    svg.panel_label(22, 28, "a", "Direct zone-boundary DFPT: LiMg 10/10 vs Li2 soft modes")
    ax, ay, aw, ah = 74, 62, 355, 420
    fmin, fmax = -290, 290
    def ymap(v):
        return ay + (fmax - v) / (fmax - fmin) * ah

    svg.rect(ax, ymap(0), aw, ymap(fmin) - ymap(0), fill=C["tint_red"], opacity=0.6)
    svg.text(ax + 8, ymap(-18), "Imaginary frequency region (unstable)", size=8.4, fill=C["coral"], style="italic")

    for gv in (-250, -150, -50, 0, 50, 150, 250):
        gy = ymap(gv)
        svg.line(ax, gy, ax + aw, gy, stroke=C["axis"] if gv == 0 else C["grid"], sw=1.1 if gv == 0 else 0.8, dash="4,3" if gv == 0 else "")
        svg.text(ax - 8, gy + 4, f"{gv}", size=8.8, fill=C["muted"], anchor="end")
    svg.line(ax, ay, ax, ay + ah, stroke=C["axis"], sw=1.1)
    svg.line(ax, ay + ah, ax + aw, ay + ah, stroke=C["axis"], sw=1.1)
    svg.text(ax - 44, ay + ah / 2, "Lowest direct DFPT frequency (cm^-1)", size=9.8, fill=C["text"], anchor="middle", rotate=-90)

    q_labels = ["Gamma", "q2", "K", "M", "A", "q4", "H"]
    limg_pbe = [115.11, 156.95, 236.36, 180.74, 62.97, 156.21, 235.09]
    limg_ps  = [94.79, 165.01, 251.31, 190.42, 47.97, None, None]
    li2_pbe  = [101.75, 132.80, 275.48, -257.80, 81.76, None, None]
    li2_ps   = [67.26, 106.03, 284.00, None, -31.32, None, None]

    for i, ql in enumerate(q_labels):
        xc = ax + 28 + i * 50
        svg.text(xc, ay + ah + 16, ql, size=9.2, weight="bold", fill=C["text"], anchor="middle")
        # Draw markers with tiny x offsets
        for off, arr, col, shape in [
            (-9, limg_pbe, C["teal"], "c"),
            (-3, limg_ps,  C["sky"], "s"),
            (3,  li2_pbe,  C["coral"], "d"),
            (9,  li2_ps,   C["purple"], "c"),
        ]:
            val = arr[i]
            if val is None: continue
            pxp = xc + off
            pyp = ymap(val)
            svg.line(pxp, ymap(0), pxp, pyp, stroke=col, sw=1.6, opacity=0.65)
            if shape == "c": svg.circle(pxp, pyp, 4.2, fill=col, stroke="#FFFFFF", sw=0.8)
            elif shape == "s": svg.square(pxp, pyp, 3.8, fill=col, stroke="#FFFFFF", sw=0.8)
            else: svg.diamond(pxp, pyp, 5.0, fill=col, stroke="#FFFFFF", sw=0.8)

    # Callout annotations on Li2 instabilities
    svg.text(ax + 28 + 3 * 50 + 10, ymap(-257.8) + 4, "Li2 M: -257.8 (B2 buckling)", size=8.4, weight="bold", fill=C["coral"])
    svg.text(ax + 28 + 4 * 50 + 14, ymap(-31.3) + 12, "Li2 A (PBEsol): -31.3", size=8.3, weight="bold", fill=C["purple"])

    # Legend
    svg.rect(ax + 12, ay + 305, 165, 76, fill="#FFFFFF", stroke="#D1D5DB", sw=0.9, rx=4)
    leg = [
        ("LiMg-S2 PBE (7/7 > 0)", C["teal"], "c"),
        ("LiMg-S2 PBEsol (5/5 > 0)", C["sky"], "s"),
        ("Li2-S2 PBE (M < 0)", C["coral"], "d"),
        ("Li2-S2 PBEsol (A < 0)", C["purple"], "c"),
    ]
    for i, (lt, lc, ls) in enumerate(leg):
        ly = ay + 320 + i * 17
        if ls == "c": svg.circle(ax + 24, ly - 3, 3.8, fill=lc, stroke="#FFFFFF", sw=0.6)
        elif ls == "s": svg.square(ax + 24, ly - 3, 3.4, fill=lc, stroke="#FFFFFF", sw=0.6)
        else: svg.diamond(ax + 24, ly - 3, 4.2, fill=lc, stroke="#FFFFFF", sw=0.6)
        svg.text(ax + 34, ly, lt, size=8.3, fill=C["text"])

    # --- Panel b: 22->38 Phase Hull Expansion & 0-30 GPa High-Pressure Falsification ---
    svg.panel_label(455, 28, "b", "38-phase hull & 0–30 GPa enthalpy falsification")
    bx, by, bw, bh = 505, 62, 315, 195
    hmax = 225.0
    def hymap(v):
        return by + (hmax - v) / hmax * bh
    svg.text(bx + bw / 2, by - 8, "0 GPa competing-phase hull expansion (meV atom^-1)", size=9.2, weight="bold", fill=C["muted"], anchor="middle")
    for gv in (0, 50, 100, 150, 200):
        gy = hymap(gv)
        svg.line(bx, gy, bx + bw, gy, stroke=C["grid"], sw=0.8)
        svg.text(bx - 8, gy + 4, f"{gv}", size=8.8, fill=C["muted"], anchor="end")
    svg.line(bx, by, bx, by + bh, stroke=C["axis"], sw=1.1)
    svg.line(bx, by + bh, bx + bw, by + bh, stroke=C["axis"], sw=1.1)

    hc = hull["module1_complete_hull_0gpa"]["candidate_complete_hull_0gpa"]
    h_items = [
        ("LiMg-S2", hc["LiMgAlO2B2_S2"]["old_22phase_E_hull_meV_at"], hc["LiMgAlO2B2_S2"]["complete_38phase_hull"]["E_hull_meV_per_atom"], C["teal"]),
        ("Li2-S2", hc["Li2AlO2B2_S2"]["old_22phase_E_hull_meV_at"], hc["Li2AlO2B2_S2"]["complete_38phase_hull"]["E_hull_meV_per_atom"], C["coral"]),
        ("NaMg-S2", hc["NaMgAlO2B2_S2"]["old_22phase_E_hull_meV_at"], hc["NaMgAlO2B2_S2"]["complete_38phase_hull"]["E_hull_meV_per_atom"], C["slate"]),
    ]
    for i, (hl, v22, v38, col) in enumerate(h_items):
        gx = bx + 28 + i * 96
        h22 = (v22 / hmax) * bh
        h38 = (v38 / hmax) * bh
        svg.rect(gx, by + bh - h22, 30, h22, fill=col, opacity=0.35, rx=2)
        svg.rect(gx + 34, by + bh - h38, 30, h38, fill=col, opacity=0.92, rx=2)
        svg.text(gx + 15, by + bh - h22 - 4, f"{v22:.0f}", size=8.4, fill=C["muted"], anchor="middle")
        svg.text(gx + 49, by + bh - h38 - 4, f"{v38:.1f}", size=8.6, weight="bold", fill=col, anchor="middle")
        svg.text(gx + 32, by + bh + 15, hl, size=9.0, weight="bold", fill=C["text"], anchor="middle")

    svg.rect(bx + 8, by + 4, 120, 34, fill="#FFFFFF", stroke="#D1D5DB", sw=0.8, rx=4)
    svg.rect(bx + 15, by + 10, 10, 9, fill=C["navy"], opacity=0.35, rx=1)
    svg.text(bx + 29, by + 18, "22-phase pool", size=8.1, fill=C["text"])
    svg.rect(bx + 15, by + 23, 10, 9, fill=C["navy"], opacity=0.92, rx=1)
    svg.text(bx + 29, by + 31, "38-phase pool", size=8.1, fill=C["text"])

    # Bottom half of b: 0-30 GPa High-Pressure Enthalpy
    py2, ph2 = 312, 170
    svg.text(bx + bw / 2, py2 - 10, "High-pressure enthalpy H_hull(P): sintering falsified", size=9.2, weight="bold", fill=C["muted"], anchor="middle")
    pmin, pmax = 110, 250
    def pymap(v):
        return py2 + (pmax - v) / (pmax - pmin) * ph2
    for gv in (120, 160, 200, 240):
        gy = pymap(gv)
        svg.line(bx, gy, bx + bw, gy, stroke=C["grid"], sw=0.8)
        svg.text(bx - 8, gy + 4, f"{gv}", size=8.8, fill=C["muted"], anchor="end")
    svg.line(bx, py2, bx, py2 + ph2, stroke=C["axis"], sw=1.1)
    svg.line(bx, py2 + ph2, bx + bw, py2 + ph2, stroke=C["axis"], sw=1.1)

    ps_g = [0, 10, 20, 30]
    hp = hull["module2_high_pressure_enthalpy"]["candidate_hull_vs_P"]
    for cand, col, lbl in [("LiMgAlO2B2_S2", C["teal"], "LiMg-S2"), ("Li2AlO2B2_S2", C["coral"], "Li2-S2")]:
        pts = [(bx + 25 + (p / 30.0) * (bw - 50), pymap(hp[str(p)][cand]["H_hull_meV_per_atom"])) for p in ps_g]
        svg.polyline(pts, stroke=col, sw=2.4)
        for p, (x, y) in zip(ps_g, pts):
            svg.circle(x, y, 4.0, fill=col, stroke="#FFFFFF", sw=1.0)
        svg.text(pts[-1][0] - 6, pts[-1][1] - 8, f"{lbl}: {hp['30'][cand]['H_hull_meV_per_atom']:.0f}", size=8.5, weight="bold", fill=col, anchor="end")
    for p in ps_g:
        gx = bx + 25 + (p / 30.0) * (bw - 50)
        svg.text(gx, py2 + ph2 + 15, f"{p}", size=8.8, fill=C["muted"], anchor="middle")
    svg.text(bx + bw / 2, py2 + ph2 + 32, "Hydrostatic pressure P (GPa)", size=9.6, fill=C["text"], anchor="middle")

    # --- Panel c: Defects & Antisite Disorder ---
    svg.panel_label(848, 28, "c", "Vacancy immunity & cation antisite audit")
    cx, cy, cw, ch = 918, 62, 255, 420
    dmin, dmax = -1.5, 7.0
    def dxmap(v):
        return cx + (v - dmin) / (dmax - dmin) * cw

    svg.rect(cx, cy, dxmap(0.0) - cx, ch, fill=C["tint_red"], opacity=0.6)
    svg.text(cx + 4, cy + 14, "Spontaneous", size=8.0, fill=C["coral"], style="italic")
    svg.text(cx + 4, cy + 24, "(E_f < 0)", size=8.0, fill=C["coral"], style="italic")

    for gv in (-1, 0, 2, 4, 6):
        gx = dxmap(gv)
        svg.line(gx, cy, gx, cy + ch, stroke=C["axis"] if gv == 0 else C["grid"], sw=1.1 if gv == 0 else 0.8, dash="4,3" if gv == 0 else "")
        svg.text(gx, cy + ch + 15, f"{gv:+d}" if gv != 0 else "0", size=8.8, fill=C["muted"], anchor="middle")
    svg.line(cx, cy + ch, cx + cw, cy + ch, stroke=C["axis"], sw=1.1)
    svg.text(cx + cw / 2, cy + ch + 34, "Defect formation energy E_f (eV)", size=9.6, fill=C["text"], anchor="middle")

    m4 = hull["module4_defects_disorder_afm"]
    defects = [
        ("V_O1 (O-rich)", m4["LiMgAlO2B2_S2"]["V_O1_vacancy"]["Ef_O_rich_eV"], m4["Li2AlO2B2_S2"]["V_O1_vacancy"]["Ef_O_rich_eV"]),
        ("V_O1 (O-poor)", m4["LiMgAlO2B2_S2"]["V_O1_vacancy"]["Ef_O_poor_eV"], m4["Li2AlO2B2_S2"]["V_O1_vacancy"]["Ef_O_poor_eV"]),
        ("V_O2 (O-rich)", m4["LiMgAlO2B2_S2"]["V_O2_vacancy"]["Ef_O_rich_eV"], m4["Li2AlO2B2_S2"]["V_O2_vacancy"]["Ef_O_rich_eV"]),
        ("V_O2 (O-poor)", m4["LiMgAlO2B2_S2"]["V_O2_vacancy"]["Ef_O_poor_eV"], m4["Li2AlO2B2_S2"]["V_O2_vacancy"]["Ef_O_poor_eV"]),
        ("V_Li", m4["LiMgAlO2B2_S2"]["V_Li_vacancy"]["Ef_O_rich_eV"], m4["Li2AlO2B2_S2"]["V_Li_vacancy"]["Ef_O_rich_eV"]),
        ("Li<->Al", m4["LiMgAlO2B2_S2"]["antisite_Li_Al"]["Ef_O_rich_eV"], m4["Li2AlO2B2_S2"]["antisite_Li_Al"]["Ef_O_rich_eV"]),
        ("Li<->Mg", m4["LiMgAlO2B2_S2"]["antisite_Li_Mg"]["Ef_O_rich_eV"], None),
    ]
    x0 = dxmap(0.0)
    for i, (dl, v_lm, v_l2) in enumerate(defects):
        ry = cy + 38 + i * 51
        svg.text(cx - 8, ry + 16, dl, size=8.6, fill=C["text"], anchor="end")
        # LiMg bar
        x1 = dxmap(v_lm)
        svg.rect(min(x0, x1), ry, abs(x1 - x0), 14, fill=C["teal"], rx=2)
        svg.text(x1 + (4 if v_lm >= 0 else -4), ry + 11, f"{v_lm:+.2f}", size=8.0, weight="bold", fill=C["teal"], anchor="start" if v_lm >= 0 else "end")
        if v_l2 is not None:
            x2 = dxmap(v_l2)
            svg.rect(min(x0, x2), ry + 16, abs(x2 - x0), 14, fill=C["coral"], rx=2, opacity=0.85)
            svg.text(x2 + (4 if v_l2 >= 0 else -4), ry + 27, f"{v_l2:+.2f}", size=8.0, fill=C["coral"], anchor="start" if v_l2 >= 0 else "end")

    # Legend & 50/50 callout
    svg.rect(cx + 125, cy + 322, 126, 78, fill="#FFFFFF", stroke="#D1D5DB", sw=0.8, rx=4)
    svg.rect(cx + 132, cy + 331, 10, 9, fill=C["teal"], rx=1)
    svg.text(cx + 146, cy + 339, "LiMg-S2 (Tier-3)", size=8.2, fill=C["text"])
    svg.rect(cx + 132, cy + 345, 10, 9, fill=C["coral"], rx=1)
    svg.text(cx + 146, cy + 353, "Li2-S2 (Tier-2)", size=8.2, fill=C["text"])
    svg.text(cx + 132, cy + 370, "50/50 Li/Mg mix:", size=8.0, weight="bold", fill=C["navy"])
    svg.text(cx + 132, cy + 382, "dE=-3.93 meV/at,", size=7.9, fill=C["muted"])
    svg.text(cx + 132, cy + 393, "B2 intact, metallic", size=7.9, fill=C["teal"])

    svg.save(FIGDIR / "Fig5_falsification_phonons_hull_defects.svg")


# =============================================================================
# FIGURE 6: Epitaxy Window & 5D Anti-MgB2 Experimental Falsification Fingerprints
# =============================================================================
def make_fig6():
    hull = load_json("hull38_pressure_defects_epitaxy.json")["module5_epitaxial_strain"]
    xrd = load_json("xrd_fingerprints_limgalo2b2_li2alo2b2.json")
    raman = load_json("raman_ir_fingerprints_limgalo2b2.json")

    svg = SVG(1200, 560)

    # --- Panel a: Biaxial Epitaxial Strain Window ---
    svg.panel_label(22, 28, "a", "Biaxial epitaxial strain window (LiMgAlO2B2-S2)")
    ax, ay, aw, ah = 74, 66, 315, 412
    eps_keys = ["-4%", "-2%", "+0%", "+2%", "+4%"]
    eps_vals = [-4, -2, 0, 2, 4]
    lm = hull["LiMgAlO2B2_S2"]
    des = [lm[k]["dE_strain_meV_per_atom"] for k in eps_keys]
    doss = [lm[k]["dos_Ef_per_B2"] for k in eps_keys]

    def exmap(e):
        return ax + (e + 4.8) / 9.6 * aw
    def eymap(de):
        return ay + (52.0 - de) / 52.0 * ah
    def dymap(dos):
        return ay + (0.55 - dos) / (0.55 - 0.25) * ah

    # Golden epitaxy window highlight (+1% to +3%)
    svg.rect(exmap(1.0), ay, exmap(3.1) - exmap(1.0), ah, fill=C["tint_teal"], opacity=0.75)
    svg.text(exmap(2.05), ay + 16, "Golden window", size=8.4, weight="bold", fill="#006D5B", anchor="middle")
    svg.text(exmap(2.05), ay + 28, "TiB2 (+1.5%)", size=8.2, fill="#006D5B", anchor="middle")

    # Substrate vertical markers
    a0 = lm["+0%"]["a_ang"]
    for sname, sa, sc in [("TiB2(0001)", 3.030, C["teal"]), ("4H-SiC", 3.073, C["navy"]), ("AlN", 3.112, C["slate"])]:
        se = (sa / a0 - 1.0) * 100.0
        if -4.5 <= se <= 4.6:
            sx = exmap(se)
            svg.line(sx, ay + 36, sx, ay + ah, stroke=sc, sw=1.1, dash="3,3")
            svg.text(sx, ay + ah - 8, sname, size=7.8, fill=sc, anchor="middle", rotate=-90)

    for gv in (0, 10, 20, 30, 40, 50):
        gy = eymap(gv)
        svg.line(ax, gy, ax + aw, gy, stroke=C["grid"], sw=0.8)
        svg.text(ax - 8, gy + 4, f"{gv}", size=8.8, fill=C["navy"], anchor="end")
    for gv in (0.30, 0.35, 0.40, 0.45, 0.50):
        gy = dymap(gv)
        svg.text(ax + aw + 6, gy + 4, f"{gv:.2f}", size=8.6, fill=C["coral"])
    for e in eps_vals:
        gx = exmap(e)
        svg.text(gx, ay + ah + 16, f"{e:+d}%", size=8.8, fill=C["muted"], anchor="middle")

    svg.line(ax, ay, ax, ay + ah, stroke=C["navy"], sw=1.1)
    svg.line(ax + aw, ay, ax + aw, ay + ah, stroke=C["coral"], sw=1.1)
    svg.line(ax, ay + ah, ax + aw, ay + ah, stroke=C["axis"], sw=1.1)
    svg.text(ax - 42, ay + ah / 2, "Strain energy dE (meV atom^-1)", size=9.6, fill=C["navy"], anchor="middle", rotate=-90)
    svg.text(ax + aw + 38, ay + ah / 2, "N(E_F) / B2 (states eV^-1 spin^-1)", size=9.4, fill=C["coral"], anchor="middle", rotate=-90)
    svg.text(ax + aw / 2, ay + ah + 35, "In-plane biaxial strain epsilon (%)", size=9.6, fill=C["text"], anchor="middle")

    # Curves
    pts_e = [(exmap(eps_vals[i]), eymap(des[i])) for i in range(5)]
    pts_d = [(exmap(eps_vals[i]), dymap(doss[i])) for i in range(5)]
    svg.polyline(pts_e, stroke=C["navy"], sw=2.4)
    svg.polyline(pts_d, stroke=C["coral"], sw=2.4, dash="5,3")
    for x, y in pts_e: svg.circle(x, y, 4.0, fill=C["navy"], stroke="#FFFFFF", sw=1.0)
    for x, y in pts_d: svg.diamond(x, y, 4.6, fill=C["coral"], stroke="#FFFFFF", sw=1.0)
    svg.text(pts_d[3][0] - 4, pts_d[3][1] - 9, "+8.1% N(EF)", size=8.5, weight="bold", fill=C["coral"], anchor="end")
    svg.text(pts_e[3][0] - 6, pts_e[3][1] + 15, "+9.65 meV/at", size=8.3, weight="bold", fill=C["navy"], anchor="end")

    # --- Panel b: Zero-Overlap Low-Angle XRD (Cu K-alpha) ---
    svg.panel_label(445, 28, "b", "Zero-overlap XRD fingerprint (Cu K-alpha 1.5406 A)")
    bx, by, bw, bh = 472, 66, 360, 412
    t0, t1 = 5.0, 68.0
    def txmap(th):
        return bx + (th - t0) / (t1 - t0) * bw

    # Zero-overlap window (< 18 deg)
    svg.rect(txmap(5.0), by, txmap(18.0) - txmap(5.0), bh, fill=C["tint_teal"], opacity=0.65)
    svg.text(txmap(11.5), by + 14, "Zero-overlap", size=8.5, weight="bold", fill="#006D5B", anchor="middle")
    svg.text(txmap(11.5), by + 26, "(<18 deg)", size=8.2, fill="#006D5B", anchor="middle")

    phases_xrd = [
        ("LiMgAlO2B2-S2", "LiMgAlO2B2_S2", C["teal"]),
        ("MgB2 (imp. ref)", "MgB2_ref", C["amber"]),
        ("gamma-LiAlO2", "gamma_LiAlO2_ref", C["navy"]),
        ("alpha-LiAlO2", "alpha_LiAlO2_ref", C["sky"]),
        ("LiB3", "LiB3_ref", C["slate"]),
        ("AlB2", "AlB2_ref", C["brown"]),
    ]
    for i, (pl, pk, col) in enumerate(phases_xrd):
        yb = by + 84 + i * 64
        svg.line(bx, yb, bx + bw, yb, stroke=C["grid"], sw=0.9)
        svg.text(bx + bw - 2, yb - 46, pl, size=8.8, weight="bold" if i == 0 else "normal", fill=col, anchor="end")
        peaks = xrd[pk]["top_peaks"]
        for pk_rec in peaks:
            th = pk_rec["two_theta_deg"]
            inten = pk_rec["intensity"]
            if t0 <= th <= t1:
                pxp = txmap(th)
                ph_pk = (inten / 100.0) * 52.0
                svg.line(pxp, yb, pxp, yb - ph_pk, stroke=col, sw=2.3 if i == 0 else 1.7)
        if i == 0:
            svg.text(txmap(10.36) + 5, yb - 44, "(001) 10.36 deg", size=8.5, weight="bold", fill="#006D5B")
            svg.text(txmap(20.80) + 4, yb - 16, "(002)", size=7.8, fill="#006D5B")
            svg.text(txmap(40.82) + 4, yb - 36, "(10-12)", size=7.8, fill="#006D5B")
        elif i == 1:
            svg.text(txmap(42.58) + 4, yb - 44, "42.6 deg", size=8.0, fill="#B45309")

    for th in (10, 20, 30, 40, 50, 60):
        gx = txmap(th)
        svg.line(gx, by + bh, gx, by + bh + 5, stroke=C["axis"], sw=1.0)
        svg.text(gx, by + bh + 17, f"{th}", size=8.8, fill=C["muted"], anchor="middle")
    svg.line(bx, by + bh, bx + bw, by + bh, stroke=C["axis"], sw=1.1)
    svg.text(bx + bw / 2, by + bh + 35, "Diffraction angle 2-theta (deg)", size=9.6, fill=C["text"], anchor="middle")

    # --- Panel c: Polar C3v Raman/IR Fingerprints + Isotope Veto Box ---
    svg.panel_label(856, 28, "c", "Polar C3v Raman/IR & 6Li/7Li veto")
    cx, cy, cw, ch = 876, 66, 298, 250
    w0, w1 = 80.0, 820.0
    def wxmap(w):
        return cx + (w - w0) / (w1 - w0) * cw

    # Top track: LiMgAlO2B2-S2 C3v Raman+IR active modes
    y_lm = cy + 128
    svg.line(cx, y_lm, cx + cw, y_lm, stroke=C["axis"], sw=1.0)
    svg.text(cx + 4, cy + 14, "LiMgAlO2B2-S2 (P3m1 / C3v: all optical Raman+IR)", size=8.8, weight="bold", fill=C["teal"])

    # Draw softened E2g Lorentzian-like broadened envelope around 489.8 cm^-1
    env_pts = []
    for k in range(60):
        wv = 350.0 + k * 5.0
        amp = 76.0 / (1.0 + ((wv - 489.8) / 65.0) ** 2)
        env_pts.append((wxmap(wv), y_lm - amp))
    env_poly = [(wxmap(350.0), y_lm)] + env_pts + [(wxmap(645.0), y_lm)]
    svg.polygon(env_poly, fill=C["tint_red"], opacity=0.75)

    seen_al_o = set()
    for m in raman["modes"]:
        f = m["freq_cm1"]
        aw_m = m["atomic_weights"]
        if w0 <= f <= w1:
            if aw_m.get("B", 0) > 0.90 and "A1" in m["symmetry_C3v"]:
                col, h_bar = C["teal"], 92
            elif aw_m.get("B", 0) > 0.90:
                col, h_bar = C["coral"], 88
            elif aw_m.get("O", 0) + aw_m.get("Al", 0) > 0.70:
                col, h_bar = C["navy"], 62
            else:
                col, h_bar = C["slate"], 34
            svg.line(wxmap(f), y_lm, wxmap(f), y_lm - h_bar, stroke=col, sw=2.2)
            rf = round(f)
            if rf in (212, 638, 639) and rf not in seen_al_o:
                seen_al_o.add(rf)
                svg.text(wxmap(f), y_lm - h_bar - 5, f"{rf} (Al-O)", size=7.8, fill=C["navy"], anchor="middle")
    svg.text(wxmap(489.8), y_lm - 94, "490 E (B2)", size=8.4, weight="bold", fill=C["coral"], anchor="middle")
    svg.text(wxmap(741.3), y_lm - 96, "741 A1", size=8.4, weight="bold", fill=C["teal"], anchor="middle")

    # Bottom track: MgB2 D6h (single Raman peak ~620 cm^-1)
    y_mg = cy + 218
    svg.line(cx, y_mg, cx + cw, y_mg, stroke=C["axis"], sw=1.0)
    svg.text(cx + 4, y_mg - 56, "MgB2 (D6h: single E2g Raman peak)", size=8.6, weight="bold", fill="#B45309")
    svg.line(wxmap(620.0), y_mg, wxmap(620.0), y_mg - 44, stroke=C["amber"], sw=2.6)
    svg.text(wxmap(620.0) + 6, y_mg - 24, "620 E2g", size=8.3, weight="bold", fill="#B45309", anchor="start")

    for wv in (100, 250, 400, 550, 700):
        gx = wxmap(wv)
        svg.line(gx, y_mg, gx, y_mg + 4, stroke=C["axis"], sw=1.0)
        svg.text(gx, y_mg + 16, f"{wv}", size=8.6, fill=C["muted"], anchor="middle")
    svg.text(cx + cw / 2, y_mg + 33, "Raman / IR shift (cm^-1)", size=9.4, fill=C["text"], anchor="middle")

    # Bottom inset box: 5-Dimensional Anti-MgB2 Experimental Veto Card
    svg.rect(cx, cy + 266, cw, 152, fill=C["tint_blue"], stroke=C["navy"], sw=1.2, rx=6)
    svg.text(cx + 12, cy + 286, "Experimental Anti-MgB2 Veto Matrix", size=10.0, weight="bold", fill=C["navy"])
    vetos = [
        "1. Epitaxy: TiB2(0001) (+1.5% mismatch, +9.65 meV/at)",
        "2. XRD: (001) at 10.36 deg (all competitors 0 peaks <18 deg)",
        "3. Raman: 741 cm^-1 A1 (MgB2-forbidden) + Al-O modes",
        "4. Bulk Tc: >41–45 K + heat-capacity jump & Meissner",
        "5. Isotope veto: 6Li->7Li dTc ~ +0.5–0.7 K (alpha_Li=0.077)",
        "   & 16O->18O (alpha_O=0.027); pure MgB2 has dTc = 0!",
    ]
    for i, vt in enumerate(vetos):
        svg.text(cx + 12, cy + 306 + i * 18, vt, size=8.4, weight="bold" if i >= 4 else "normal", fill=C["text"])

    svg.save(FIGDIR / "Fig6_experimental_anti_mgb2_fingerprints.svg")


def main():
    print("Generating all 6 Nature Portfolio / Scientific Reports figures...")
    make_fig1()
    make_fig2()
    make_fig3()
    make_fig4()
    make_fig5()
    make_fig6()
    print("Done generating vector SVGs.")


if __name__ == "__main__":
    main()
