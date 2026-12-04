#!/usr/bin/env python3
"""Deterministic publication figures. PDF/SVG have editable vector text; PNG is 450 dpi (600 dpi for the WebGL Fermi figure).
Data provenance is written to figures/v11/manifest.json. No generative images or invented curves.
"""
from pathlib import Path
import hashlib
import json
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
D = ROOT / "data"
O = ROOT / "figures/v11"
O.mkdir(parents=True, exist_ok=True)

C = {
    "blue": "#0072B2",
    "orange": "#D55E00",
    "green": "#009E73",
    "purple": "#CC79A7",
    "sky": "#56B4E9",
    "yellow": "#E69F00",
    "gray": "#777777",
    "black": "#222222",
}
EL = {
    "B": C["blue"],
    "Li": C["purple"],
    "Mg": C["green"],
    "Al": C["yellow"],
    "O": C["orange"],
}

plt.rcParams.update(
    {
        "font.family": "sans-serif",
        "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"],
        "font.size": 7,
        "axes.labelsize": 7,
        "axes.titlesize": 7,
        "xtick.labelsize": 6.5,
        "ytick.labelsize": 6.5,
        "legend.fontsize": 6,
        "axes.linewidth": 0.65,
        "lines.linewidth": 1.0,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "svg.fonttype": "none",
        "axes.spines.top": False,
        "axes.spines.right": False,
        "xtick.direction": "out",
        "ytick.direction": "out",
        "savefig.facecolor": "white",
        "figure.facecolor": "white",
        "mathtext.fontset": "dejavusans",
    }
)


def load(n):
    return json.loads((D / (n + ".json")).read_text())


def tag(ax, l, x=-0.12):
    if getattr(ax, "name", "") == "3d":
        ax.text2D(-0.06, 1.04, l, transform=ax.transAxes, fontweight="bold", fontsize=8)
    else:
        ax.text(
            x,
            1.04,
            l,
            transform=ax.transAxes,
            fontweight="bold",
            fontsize=8,
            va="bottom",
        )


def path_axis(ax, x):
    ax.set_xticks(
        x["tick_positions"],
        [r"$\Gamma$" if l == "Gamma" else l for l in x["tick_labels"]],
    )
    ax.set_xlim(x["tick_positions"][0], x["tick_positions"][-1])
    for t in x["tick_positions"][1:-1]:
        ax.axvline(t, color=".85", lw=0.5, zorder=0)


def save(fig, name, sources):
    fig.savefig(O / (name + ".pdf"))
    fig.savefig(O / (name + ".svg"))
    fig.savefig(O / (name + ".png"), dpi=450)
    plt.close(fig)
    manifest[name] = {
        "sources": [
            {
                "file": str(p.relative_to(ROOT)),
                "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
            }
            for p in sources
        ],
        "width_mm": 180,
        "formats": ["PDF", "SVG", "PNG 450 dpi"],
    }


def src(*n):
    return [D / (s + ".json") for s in n]


def sub(rows=1, cols=2, h=2.65, **kw):
    return plt.subplots(rows, cols, figsize=(180 / 25.4, h), layout="constrained", **kw)


manifest = {}
P = load("pairing_v11")
H = load("hull38_pressure_defects_epitaxy")
NEW = load("hull_reference_v11")
G = load("p3m1_s2_gamma_and_al_ga_controls")
Z = load("zone_boundary_A_M_disorder_cdw")
COMP = load("compute_ledger_summary")
K = load("kohn_anomaly_and_defects_v11")
S = load("phonon_spectra_v11") if (D / "phonon_spectra_v11.json").exists() else {}
E = load("electronic_spectra_v11") if (D / "electronic_spectra_v11.json").exists() else {}

# Fig 1: workflow + runs, wall-hours, AND CPU core-hours (resolves 4-MPI parallelism visual ambiguity).
f = plt.figure(figsize=(180 / 25.4, 3.85), layout="constrained")
gs = f.add_gridspec(2, 3, height_ratios=[1.0, 0.95])
a = f.add_subplot(gs[0, :])
a.set_axis_off()
tag(a, "a", x=0.0)
boxes = [
    ("Physical principle", "Strong-bond electrons at $E_F$"),
    ("Mechanistic proposal", "LLM hypothesis + alternatives"),
    ("DFT / DFPT tests", "Structure, carriers, pairing"),
    ("Evidence decision", "Retain, revise or falsify"),
]
for i, (title, body) in enumerate(boxes):
    x = 0.01 + i * 0.25
    a.text(
        x + 0.112,
        0.65,
        title,
        ha="center",
        va="center",
        weight="bold",
        transform=a.transAxes,
    )
    a.text(
        x + 0.112,
        0.42,
        body,
        ha="center",
        va="center",
        transform=a.transAxes,
        fontsize=6.5,
    )
    a.plot(
        [x, x + 0.225, x + 0.225, x, x],
        [0.25, 0.25, 0.82, 0.82, 0.25],
        color=C["blue"],
        lw=0.8,
        transform=a.transAxes,
    )
    if i < 3:
        a.annotate(
            "",
            xy=(x + 0.248, 0.54),
            xytext=(x + 0.227, 0.54),
            xycoords="axes fraction",
            arrowprops=dict(arrowstyle="->", lw=0.8),
        )
a.text(
    0.5,
    0.06,
    "Scientific contract + provenance harness + bounded desktop calculations",
    ha="center",
    transform=a.transAxes,
)
for j, (key, yl, fmt) in enumerate(
    [
        ("runs", "Archived QE runs", "{:.0f}"),
        ("wall_hours", "Job wall time (h)", "{:.2f}"),
        ("core_hours", "Estimated CPU core-hours", "{:.2f}"),
    ]
):
    ax = f.add_subplot(gs[1, j])
    tag(ax, chr(98 + j), x=-0.16)
    vs = [COMP["phase_comparison"][k][key] for k in COMP["phase_comparison"]]
    ax.bar([0, 1], vs, color=[C["gray"], C["blue"]], width=0.52)
    ax.set_xticks([0, 1], ["Phase I\n1-MPI harness", "Phase II\n4-MPI harness"])
    ax.set_ylabel(yl)
    ax.set_ylim(0, max(vs) * 1.24)
    for x, v in enumerate(vs):
        ax.text(x, v + max(vs) * 0.035, fmt.format(v), ha="center", fontsize=6.5)
save(f, "Fig1_workflow", src("compute_ledger_summary"))

# Fig 2: coordinate-exact shaded SVG scene shared with the interactive viewer.
from export_crystal_figure_v11 import publish as publish_crystal

manifest["Fig2_structure"] = publish_crystal()


# Electronic panels: scalar-relativistic, actual Lowdin orbital projections + near-EF zoom inset where O 2p dominates full scale.
def electronic(tag0, name, inset_ylim=None, mark_c3v=False):
    if tag0 not in E:
        return
    d = E[tag0]
    f, axs = sub(1, 2, h=3.35, gridspec_kw={"width_ratios": [1.38, 1.02]})
    a, b = axs
    tag(a, "a", x=-0.10)
    tag(b, "b", x=-0.12)
    dist = np.array(d["distance_2pi_over_a"])
    for band in d["bands_eV"]:
        a.plot(dist, band, color=C["black"], lw=0.65)
    path_axis(a, d)
    a.set_ylim(-6, 5)
    a.axhline(0, color=C["orange"], ls="--", lw=0.75)
    a.set_ylabel("$E-E_F$ (eV)")
    a.set_xlabel("Wave vector")
    if mark_c3v:
        # Highlight the symmetry-allowed C3v avoided crossing near EF and Band-12 Gamma->A dispersion.
        x_ac = float(dist[4])
        a.plot(x_ac, -0.06, "o", ms=4.2, mfc="none", mec=C["blue"], mew=0.9, zorder=5)
        a.annotate(
            "$C_{3v}$ avoided\ncrossing",
            xy=(x_ac + 0.015, 0.05),
            xytext=(dist[17], 1.15),
            arrowprops=dict(arrowstyle="->", lw=0.55, color=C["blue"]),
            fontsize=5.8,
            color=C["blue"],
            ha="left",
        )
    en = np.array(d["energy_eV"])
    b.plot(en, d["total_dos"], color=C["black"], label="Total", lw=1.05)
    groups = {
        "B $p_x+p_y$": ["B px+py"],
        "B $p_z$": ["B pz"],
        "O $p$": ["O p"],
        "Al $s+p$": ["Al s", "Al p"],
        "Li / Mg": [k for k in d["pdos"] if k.startswith(("Li ", "Mg "))],
    }
    colors = [C["blue"], C["sky"], C["orange"], C["yellow"], C["green"]]
    curves = {}
    for (label, gkeys), col in zip(groups.items(), colors):
        if any(k in d["pdos"] for k in gkeys):
            y = np.sum([d["pdos"][k] for k in gkeys if k in d["pdos"]], axis=0)
            curves[label] = (y, col)
            b.plot(en, y, label=label, color=col, lw=0.9)
    ymax_full = float(np.max(np.asarray(d["total_dos"])[(en >= -12) & (en <= 5)]))
    top_y = ymax_full * (1.12 if inset_ylim else 1.08)
    if inset_ylim is not None:
        b.plot([0, 0], [0, top_y * 0.42], color=".4", lw=0.7, ls="--")
    else:
        b.axvline(0, color=".4", lw=0.7, ls="--")
    b.set_xlim(-12, 5)
    b.set_ylim(0, top_y)
    b.set(
        xlabel="$E-E_F$ (eV)",
        ylabel="DOS (states eV$^{-1}$ cell$^{-1}$; both spins)",
    )
    b.legend(frameon=False, loc="upper left", fontsize=5.8, handlelength=1.2)
    if inset_ylim is not None:
        ibox = [0.66, 0.50, 0.32, 0.45] if tag0 == "Li2AlO2B2_S2" else [0.59, 0.50, 0.39, 0.45]
        ins = b.inset_axes(ibox)
        ins.set_facecolor("white")
        mask = (en >= -1.5) & (en <= 1.5)
        ins.plot(en[mask], np.array(d["total_dos"])[mask], color=C["black"], lw=0.9)
        for label, (y, col) in curves.items():
            ins.plot(en[mask], y[mask], color=col, lw=0.8)
        ins.axvline(0, color=".4", lw=0.6, ls="--")
        ins.set_xlim(-1.5, 1.5)
        ins.set_ylim(0, inset_ylim)
        ins.set_xticks([-1, 0, 1])
        ins.tick_params(labelsize=5.5, pad=1.5)
        ins.set_title("Near $E_F$ (±1.5 eV)", fontsize=5.8, pad=2)
        ins.spines["top"].set_visible(True)
        ins.spines["right"].set_visible(True)
    save(f, name, src("electronic_spectra_v11"))


electronic("LiMgAlO2B2_S2", "Fig3_electronic", inset_ylim=1.45, mark_c3v=True)
electronic("ref_MgB2", "FigS3_mgb2_electronic", inset_ylim=None)
electronic("Li2AlO2B2_S2", "FigS5_li2_electronic", inset_ylim=2.05)

# Fig 4: preserve the checked, browser-rendered Fermi sheets and vector labels.
from export_fermi_figure_v11 import publish as publish_fermi

manifest["Fig4_fermi_surfaces"] = publish_fermi()


# Shared-frequency phonon/DOS/a2F panels with explicit Kohn-anomaly / zone-boundary markers.
def phonon(key, name, limits=(-30, 1050)):
    if key not in S:
        return
    d = S[key]
    f, axs = sub(1, 3, h=3.25, gridspec_kw={"width_ratios": [2.25, 1, 1.1]}, sharey=True)
    a, b, c = axs
    for ax, l in zip(axs, "abc"):
        tag(ax, l, x=-0.10 if l == "a" else -0.14)
    for band in np.array(d["bands_cm1"]).T:
        a.plot(d["q_distance"], band, color=C["black"], lw=0.65)
    path_axis(a, d)
    a.axhline(0, color=".4", ls="--", lw=0.6)
    a.set_ylim(*limits)
    a.set(ylabel="Frequency (cm$^{-1}$)", xlabel="Wave vector")
    if key == "limg_pbe_q332":
        a.set_ylim(-30, 1105)
        tk = d["tick_positions"]
        h1 = a.plot(
            [tk[0], tk[3]],
            [489.78, 489.78],
            "D",
            ms=3.6,
            mfc="white",
            mec=C["orange"],
            mew=0.95,
            clip_on=False,
            zorder=6,
            label=r"$\Gamma$ B–B $E$ ($12\times12\times4$): 489.8",
        )[0]
        h2 = a.plot(
            [tk[4], tk[7]],
            [631.52, 631.52],
            "s",
            ms=3.5,
            mfc="white",
            mec=C["purple"],
            mew=0.95,
            clip_on=False,
            zorder=6,
            label=r"$A$ B–B $E$ ($8\times8\times4$): 631.5",
        )[0]
        a.legend(
            handles=[h1, h2],
            frameon=False,
            loc="upper center",
            ncol=2,
            fontsize=5.6,
            handletextpad=0.3,
            columnspacing=0.9,
        )
    if key == "limg_pbesol_q331":
        a.set_ylim(-30, 1105)
        tk = d["tick_positions"]
        h2 = a.plot(
            [tk[4], tk[7]],
            [595.83, 595.83],
            "s",
            ms=3.5,
            mfc="white",
            mec=C["purple"],
            mew=0.95,
            clip_on=False,
            zorder=6,
            label=r"Direct $A$ B–B $E$ ($8\times8\times4$): 595.8 cm$^{-1}$",
        )[0]
        a.legend(handles=[h2], frameon=False, loc="upper center", fontsize=5.7)
    b.plot(d["phdos_total"], d["phdos_omega_cm1"], color=C["black"], label="Total")
    for el in [e for e in ["B", "Al", "Mg", "Li", "O"] if e in d["phdos_by_element"]]:
        b.plot(
            d["phdos_by_element"][el],
            d["phdos_omega_cm1"],
            color=EL[el],
            label=el,
            lw=0.8,
        )
    b.set(xlabel="Phonon DOS\n(states / cm$^{-1}$ / cell)", xlim=(0, None))
    b.legend(frameon=False, loc="upper right", handlelength=1.2)
    c.plot(d["a2F"], d["omega_cm1"], color=C["blue"], label=r"$\alpha^2F$")
    c.set(xlabel=r"$\alpha^2F(\omega)$", xlim=(0, None))
    cx = c.twiny()
    cx.plot(d["cumulative_lambda"], d["omega_cm1"], color=C["orange"], ls="--")
    cx.set_xlabel(r"$\lambda(\omega)$")
    cx.spines["top"].set_visible(True)
    cx.set_xlim(0, max(1.0, d["native_lambda"] * 1.12))
    c.text(
        0.05,
        0.96,
        r"$\lambda_{\rm int}=$" + f"{d['native_lambda']:.3f}",
        va="top",
        transform=c.transAxes,
        fontsize=6.5,
    )
    if key == "li2_pbe_q331":
        a.plot(d["tick_positions"][1], -257.8, "v", ms=4.2, color=C["orange"], zorder=5)
        a.annotate(
            "Direct M: −257.8",
            xy=(d["tick_positions"][1], -242.0),
            xytext=(0.30, -178),
            arrowprops={"arrowstyle": "-", "lw": 0.6, "color": ".35"},
            fontsize=6.3,
        )
        a.set_ylim(-295, 1050)
    extra = ["kohn_anomaly_and_defects_v11"] if key in ("limg_pbe_q332", "limg_pbesol_q331") else []
    save(f, name, src("phonon_spectra_v11", *extra))


phonon("limg_pbe_q332", "Fig5_phonon_epc")
phonon("mgb2_pbe_q442", "FigS4_mgb2_phonon", (-20, 950))
phonon("li2_pbe_q331", "FigS6_li2_phonon")
phonon("limg_pbesol_q331", "FigS8_independent_phonon")

# Fig 6: main isotope-free pairing estimates at fixed sigma and explicitly separate benchmark.
f, axs = sub(1, 2, h=2.85)
a, b = axs
tag(a, "a")
tag(b, "b")
keys = ["limg_pbe_q332", "limg_pbesol_q331", "mgb2_pbe_q442"]
labels = ["LiMg: PBE $3×3×2$", "LiMg: PBEsol $3×3×1$", "MgB$_2$: PBE $4×4×2$"]
for key, label, col, sty in zip(
    keys, labels, [C["blue"], C["green"], C["gray"]], ["-", "--", ":"]
):
    d = P["systems"][key]["by_sigma"]["0.015"]
    a.plot(
        [float(x) for x in d["Tc_K"]],
        list(d["Tc_K"].values()),
        sty,
        color=col,
        label=label,
    )
a.axhline(39, color=C["orange"], ls="-.", lw=0.8, label="MgB$_2$ experiment: 39 K")
a.set(
    xlabel=r"Coulomb pseudopotential $\mu^*$",
    ylabel="$T_c$ (K)",
    ylim=(0, 55),
)
a.legend(frameon=False, loc="lower left", fontsize=6)
x = np.arange(3)
ls = [P["systems"][k]["by_sigma"]["0.015"]["lambda_BZ"] for k in keys]
b.bar(x, ls, color=[C["blue"], C["green"], C["gray"]], width=0.5)
b.set_xticks(x, ["LiMg\nPBE", "LiMg\nPBEsol", "MgB$_2$\nPBE"])
b.set(ylabel=r"$\lambda$ (dimensionless)", ylim=(0, 1.05))
for i, v in enumerate(ls):
    b.text(i, v + 0.035, f"{v:.3f}", ha="center")
save(f, "Fig6_pairing", src("pairing_v11"))

# Fig 7: finite-pool metastability, pressure, defect energies. Separate thermodynamic scopes.
f, axs = sub(1, 3, h=2.95)
a, b, c = axs
for ax, l in zip(axs, "abc"):
    tag(ax, l, x=-0.14)
a.bar(
    [0, 1, 2],
    [
        NEW["candidates"][t]["hull"]["E_hull_meV_per_atom"]
        for t in ["LiMgAlO2B2_S2", "Li2AlO2B2_S2", "NaMgAlO2B2_S2"]
    ],
    color=[C["blue"], C["orange"], C["gray"]],
    width=0.5,
)
a.set_xticks([0, 1, 2], ["LiMg", "Li$_2$", "NaMg"])
a.set_ylabel("$E_{\\mathrm{hull}}$ (meV atom$^{-1}$)")
a.set_ylim(0, 210)
hp = H["module2_high_pressure_enthalpy"]["candidate_hull_vs_P"]
xx = sorted(map(int, hp))
for t, col, lab in [
    ("LiMgAlO2B2_S2", C["blue"], "LiMg"),
    ("Li2AlO2B2_S2", C["orange"], "Li$_2$"),
]:
    b.plot(
        xx,
        [hp[str(x)][t]["H_hull_meV_per_atom"] for x in xx],
        "o-",
        ms=3,
        color=col,
        label=lab,
    )
b.set(xlabel="Pressure (GPa)", ylabel="$H_{\\mathrm{hull}}$ (meV atom$^{-1}$)")
b.legend(frameon=False)
defs = H["module4_defects_disorder_afm"]["LiMgAlO2B2_S2"]
names = ["V_O1_vacancy", "V_O2_vacancy", "V_Li_vacancy", "antisite_Li_Al", "antisite_Li_Mg"]
for i, n in enumerate(names):
    v = defs[n]
    c.plot(
        [i, i],
        [v["Ef_O_poor_eV"], v["Ef_O_rich_eV"]],
        color=C["blue"],
        lw=2,
    )
    c.plot(i, v["Ef_O_poor_eV"], "o", ms=3.2, color=C["blue"])
    c.plot(i, v["Ef_O_rich_eV"], "s", ms=3.2, color=C["orange"])
c.axhline(0, color=".4", ls="--", lw=0.6)
c.set_xticks(range(5), ["$V_{\\mathrm{O1}}$", "$V_{\\mathrm{O2}}$", "$V_{\\mathrm{Li}}$", "Li/Al", "Li/Mg"], rotation=25)
c.set_ylabel("Defect formation energy (eV)")
c.legend(
    [
        Line2D([], [], marker="o", ls="", color=C["blue"]),
        Line2D([], [], marker="s", ls="", color=C["orange"]),
    ],
    ["O-poor", "O-rich"],
    frameon=False,
)
save(f, "Fig7_stability", src("hull_reference_v11", "hull38_pressure_defects_epitaxy"))

# Fig S11: XRD sticks and symmetry-mode frequencies across BOTH 12x12x4 and 9x9x4 Sternheimer grids.
f, axs = sub(1, 2, h=3.15)
a, b = axs
tag(a, "a")
tag(b, "b")
xd = load("xrd_fingerprints_limgalo2b2_li2alo2b2")
rm = load("raman_ir_fingerprints_limgalo2b2")
for j, (t, col, lab) in enumerate(
    [
        ("LiMgAlO2B2_S2", C["blue"], "LiMgAlO$_2$B$_2$–S2"),
        ("MgB2_ref", C["gray"], "MgB$_2$ reference"),
    ]
):
    peaks = xd[t]["top_peaks"]
    off = 125 * (1 - j)
    a.vlines(
        [p["two_theta_deg"] for p in peaks],
        off,
        [off + p["intensity"] for p in peaks],
        color=col,
        lw=1,
    )
    a.text(77, off + 85, lab, ha="right", fontsize=6.5)
a.annotate(
    "(001) 10.36°",
    xy=(10.358, 225),
    xytext=(20, 240),
    arrowprops={"arrowstyle": "-", "lw": 0.6},
    fontsize=6.5,
)
a.set(
    xlim=(5, 80),
    ylim=(-5, 260),
    xlabel=r"$2\theta$ (degrees; Cu K$\alpha$)",
    ylabel="Relative intensity (offset; each maximum = 100)",
)
for y, sym, col in [(0, "A1", C["orange"]), (1, "E ", C["blue"])]:
    fs = sorted({m["freq_cm1"] for m in rm["modes"] if m["symmetry_C3v"].startswith(sym)})
    if y == 1:
        fs = [x for x in fs if abs(x - 489.78) > 0.5]
    b.vlines(fs, y - 0.22, y + 0.22, color=col, lw=1.4)
# Distinguish the Kohn-sensitive B-B E doublet (489.8 cm^-1 on 12x12x4 vs 830.0 cm^-1 on 9x9x4) cleanly from 484.5 cm^-1
b.vlines([489.78], 1 - 0.22, 1 + 0.22, color=C["purple"], lw=1.6)
b.plot([489.78], [1 + 0.23], "D", ms=2.8, mfc="white", mec=C["purple"], mew=0.85, zorder=5)
b.vlines([830.00], 1 - 0.22, 1 + 0.22, color=C["purple"], lw=1.6, ls="--")
b.plot([830.00], [1 + 0.23], "D", ms=2.8, mfc="white", mec=C["purple"], mew=0.85, zorder=5)
b.annotate(
    "",
    xy=(830.0, 1.33),
    xytext=(489.78, 1.33),
    arrowprops=dict(arrowstyle="<->", lw=0.75, color=C["purple"]),
)
b.text(
    610.0,
    1.39,
    r"B–B $E$ Kohn shift: 489.8 ($12\times12\times4$) $\leftrightarrow$ 830.0 ($9\times9\times4$)",
    ha="center",
    va="bottom",
    fontsize=5.4,
    color=C["purple"],
)
b.set(
    xlim=(70, 965),
    ylim=(-0.55, 1.75),
    yticks=[0, 1],
    yticklabels=["$A_1$", "$E$"],
    xlabel=r"Calculated $\Gamma$ optical frequency (cm$^{-1}$)",
)
b.text(
    0.03,
    0.97,
    "Allowed-mode markers; no intensity prediction",
    va="top",
    transform=b.transAxes,
    fontsize=6.1,
)
save(
    f,
    "FigS11_fingerprints",
    src(
        "xrd_fingerprints_limgalo2b2_li2alo2b2",
        "raman_ir_fingerprints_limgalo2b2",
        "kohn_anomaly_and_defects_v11",
    ),
)

# S1: causal Al/Ga controls and prototype descent.
f, axs = sub(1, 2, h=2.8)
a, b = axs
tag(a, "a")
tag(b, "b")
for i, (al, ga) in enumerate(
    [
        ("LiMgAlO2B2_S2", "LiMgGaO2B2_S2"),
        ("Li2AlO2B2_S2", "Li2GaO2B2_S2"),
    ]
):
    va = G["candidates"][al]["dos"]["N_EF_per_cell"]
    vg = G["ga_controls"][ga]["dos"]["N_EF_per_cell"]
    a.bar(i - 0.16, va, 0.3, color=C["blue"], label="Al spacer" if i == 0 else None)
    a.bar(i + 0.16, vg, 0.3, color=C["yellow"], label="Ga spacer" if i == 0 else None)
a.set_xticks([0, 1], ["LiMg", "Li$_2$"])
a.set_ylabel("$N(E_F)$ (states eV$^{-1}$ spin$^{-1}$ cell$^{-1}$)")
a.legend(frameon=False)
b.bar(
    [0, 1, 2],
    [
        G["candidates"][t]["dE_S2_minus_O1_meV_per_atom"]
        for t in ["LiMgAlO2B2_S2", "Li2AlO2B2_S2", "NaMgAlO2B2_S2"]
    ],
    color=[C["blue"], C["orange"], C["gray"]],
    width=0.5,
)
b.set_xticks([0, 1, 2], ["LiMg", "Li$_2$", "NaMg"])
b.set_ylabel("$E_{S2}-E_{O1}$ (meV atom$^{-1}$)")
b.axhline(0, color=".4", lw=0.6)
save(f, "FigS1_controls", src("p3m1_s2_gamma_and_al_ga_controls"))

# S2: stage compute record (runs, wall-hours, and core-hours).
f, axs = sub(1, 3, h=2.75)
a, b, c = axs
tag(a, "a", x=-0.16)
tag(b, "b", x=-0.12)
tag(c, "c", x=-0.12)
st = [x for x in COMP["by_stage"] if "Phase I:" not in x]
st = sorted(st, key=lambda x: x.split(":")[0])
labs = ["Al$_8$O$_8$CN", "Interfaces", "Six routes", "S2 search", "Independent tests"]
a.barh(labs, [COMP["by_stage"][x]["runs"] for x in st], color=C["blue"])
a.set_xlabel("Archived QE runs")
b.barh(labs, [COMP["by_stage"][x]["wall_hours"] for x in st], color=C["gray"])
b.set_xlabel("Job wall time (h)")
b.set_yticklabels([])
c.barh(labs, [COMP["by_stage"][x]["core_hours"] for x in st], color=C["green"])
c.set_xlabel("Estimated core-hours")
c.set_yticklabels([])
save(f, "FigS2_compute_audit", src("compute_ledger_summary"))

# S7: broadening sensitivity, explicitly not convergence proof.
f, axs = sub(1, 2, h=2.85)
a, b = axs
tag(a, "a")
tag(b, "b")
for key, lab, col, sty in zip(
    keys, labels, [C["blue"], C["green"], C["gray"]], ["o-", "s--", "^:"]
):
    d = P["systems"][key]["by_sigma"]
    xx = [float(k) for k in d]
    a.plot(xx, [v["lambda_BZ"] for v in d.values()], sty, color=col, ms=3, label=lab)
    b.plot(xx, [v["Tc_K"]["0.10"] for v in d.values()], sty, color=col, ms=3)
a.set(xlabel="Electronic broadening σ (Ry)", ylabel=r"$\lambda$")
b.set(xlabel="Electronic broadening σ (Ry)", ylabel=r"$T_c$ (K; $\mu^*=0.10$)")
a.legend(frameon=False, fontsize=6)
for ax in axs:
    ax.axvline(0.015, color=".7", ls="--", lw=0.7)
save(f, "FigS7_broadening", src("pairing_v11"))

# S9: both Cartesian displacement norm |u|^2 and mass-weighted polarization norm |e|^2.
f, axs = sub(1, 3, h=2.85, sharey=False)
a, b, c = axs
for ax, l in zip(axs, "abc"):
    tag(ax, l, x=-0.16)
mp = K["modal_participation_comparison"]
wlabs = ["<150", "150–400", "400–600", ">600"]
for ax, key, title in [
    (a, "displacement_norm_by_element", r"Displacement norm $|\mathbf{u}|^2$"),
    (b, "mass_polarization_norm_by_element", r"Mass-weighted norm $|\mathbf{e}|^2$"),
]:
    bottom = np.zeros(4)
    for el in EL:
        vals = np.array(mp[key][el])
        ax.bar(
            np.arange(4),
            vals,
            bottom=bottom,
            color=EL[el],
            label=el,
            width=0.58,
        )
        bottom += vals
    ax.set_xticks(range(4), wlabs, rotation=20)
    ax.set_xlabel("Frequency window (cm$^{-1}$)")
    ax.set_title(title, fontsize=6.5)
    ax.set_ylim(0, 0.48)
a.set_ylabel(r"Weighted $\lambda$ contribution")
a.legend(frameon=False, ncol=2, fontsize=5.8)
li_d = np.array(mp["displacement_norm_by_element"]["Li"])
li_m = np.array(mp["mass_polarization_norm_by_element"]["Li"])
xx = np.arange(4)
c.bar(xx - 0.16, li_d, width=0.30, color=EL["Li"], label=r"$|\mathbf{u}|^2$ (91.4%)")
c.bar(xx + 0.16, li_m, width=0.30, color=C["blue"], label=r"$|\mathbf{e}|^2$ (92.9%)")
c.set_xticks(xx, wlabs, rotation=20)
c.set_xlabel("Frequency window (cm$^{-1}$)")
c.set_ylabel(r"Li-weighted $\lambda$ contribution")
c.set_title("Li window comparison", fontsize=6.5)
c.set_ylim(0, 0.18)
c.legend(frameon=False, loc="upper left", fontsize=5.7)
save(
    f,
    "FigS9_mode_participation",
    src("pairing_v11", "phonon_spectra_v11", "kohn_anomaly_and_defects_v11"),
)

# S10: constrained model sensitivities, fixed total lambda and detailed balance.
f, axs = sub(1, 2, h=2.85)
a, b = axs
tag(a, "a")
tag(b, "b")
scan = P["two_band_sensitivity"]["scans"]
scan_12_13 = P["two_band_sensitivity"]["scans_bands_12_13"]
for r, col in zip([1.0, 1.5, 2.72], [C["gray"], C["green"], C["blue"]]):
    v = [v for v in scan if v["r"] == r]
    a.plot(
        [v["t"] for v in v],
        [v["Tc_K"]["0.12"] for v in v],
        "o-",
        ms=3,
        color=col,
        label=f"$r = {r:g}$ ($f=0.419$)" if r == 2.72 else f"$r = {r:g}$",
    )
v_alt = [v for v in scan_12_13 if v["r"] == 2.72]
a.plot(
    [v["t"] for v in v_alt],
    [v["Tc_K"]["0.12"] for v in v_alt],
    "s--",
    ms=2.8,
    color=C["purple"],
    label="$r = 2.72$ ($f=0.580$)",
)
a.set(
    xlabel="Normalized interband pairing fraction $t$",
    ylabel=r"Model $T_c$ (K; $\mu^*=0.12$)",
)
a.legend(frameon=False, fontsize=5.6)
for mu, col in zip(["0.10", "0.13", "0.15"], [C["blue"], C["orange"], C["green"]]):
    v = [v for v in scan if v["t"] == 0.5]
    b.plot(
        [v["r"] for v in v],
        [v["Tc_K"][mu] for v in v],
        "o-",
        ms=3,
        color=col,
        label=r"$\mu^*=$" + mu + (" ($f=0.419$)" if mu == "0.13" else ""),
    )
v_alt_b = [v for v in scan_12_13 if v["t"] == 0.5]
b.plot(
    [v["r"] for v in v_alt_b],
    [v["Tc_K"]["0.13"] for v in v_alt_b],
    "s--",
    ms=2.8,
    color=C["purple"],
    label=r"$\mu^*=0.13$ ($f=0.580$)",
)
b.set(xlabel="Assumed row-coupling ratio $r$", ylabel="Model $T_c$ (K)")
b.legend(frameon=False, fontsize=5.6)
save(f, "FigS10_two_band_sensitivity", src("pairing_v11"))

(O / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
print("Generated", len(manifest), "figures:", ", ".join(manifest))
