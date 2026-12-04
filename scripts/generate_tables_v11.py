#!/usr/bin/env python3
"""Create manuscript tables directly from the released numerical data."""
from pathlib import Path
import json
import numpy as np
from ase.io import read
import spglib

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "manuscript/latex/tables_v11"
OUT.mkdir(exist_ok=True)


def load(n):
    return json.loads((ROOT / "data" / f"{n}.json").read_text())


def chem_formula(comp_dict):
    parts = []
    for el, n in sorted(comp_dict.items()):
        if n == 1:
            parts.append(el)
        else:
            parts.append(f"{el}$_{{{n}}}$")
    return "".join(parts)


P = load("pairing_v11")
H = load("hull_reference_v11")
E = load("electronic_spectra_v11")
K = load("kohn_anomaly_and_defects_v11")
COMP = load("compute_ledger_summary")

labels = {
    "limg_pbe_q332": r"$\mathrm{LiMgAlO_2B_2}$--S2 (PBE)",
    "limg_pbesol_q331": r"$\mathrm{LiMgAlO_2B_2}$--S2 (PBEsol)",
    "mgb2_pbe_q442": r"$\mathrm{MgB_2}$ reference (PBE)",
    "li2_pbe_q331": r"$\mathrm{Li_2AlO_2B_2}$--S2 (diagnostic)",
}
keys = list(labels)


def table(name, caption, header, rows, cols, notes="", label=None):
    s = r"\begin{table}[htbp]\centering" + "\n" + r"\caption{" + caption + "}\n"
    if label:
        s += r"\label{" + label + "}\n"
    s += (
        r"\small\renewcommand{\arraystretch}{1.16}\setlength{\tabcolsep}{4pt}"
        + "\n"
        + r"\begin{tabularx}{\linewidth}{@{}"
        + cols
        + r"@{}}\toprule"
        + "\n"
    )
    s += " & ".join(header) + r" \\ \midrule" + "\n"
    s += "\n".join(" & ".join(map(str, row)) + r" \\" for row in rows)
    s += "\n" + r"\bottomrule\end{tabularx}" + "\n"
    if notes:
        s += r"\par\smallskip\raggedright\footnotesize " + notes + "\n"
    s += r"\end{table}" + "\n"
    (OUT / (name + ".tex")).write_text(s)


# Main Table 1
rows = []
for k in keys[:3]:
    d = P["systems"][k]["by_sigma"]["0.015"]
    q = {
        "limg_pbe_q332": "3/3/2",
        "limg_pbesol_q331": "3/3/1",
        "mgb2_pbe_q442": "4/4/2",
    }[k]
    rows.append(
        [
            labels[k],
            q,
            f"{d['lambda_BZ']:.4f}",
            f"{d['omega_log_K']:.1f}",
            f"{d['omega_2_K']:.1f}",
            " / ".join(
                f"{d['Tc_K'][m]:.1f}" for m in ["0.10", "0.12", "0.13", "0.15"]
            ),
        ]
    )
table(
    "main_pairing",
    r"Direct mode-summed harmonic pairing parameters at $\sigma=0.015$ Ry.",
    [
        r"System",
        r"$q$ mesh",
        r"$\lambda$",
        r"$\omega_{\log}$ (K)",
        r"$\omega_2$ (K)",
        r"$T_c$ (K): $\mu^*=0.10/0.12/0.13/0.15$",
    ],
    rows,
    "Yccccc",
    r"$q$ mesh is written as $n_1/n_2/n_3$. Sternheimer linear-response SCF / dense EPC meshes are $9\times9\times4 \to 18\times18\times8$ (LiMg PBE), $9\times9\times3 \to 18\times18\times6$ (LiMg PBEsol) and $12\times12\times8 \to 24\times24\times16$ ($\mathrm{MgB_2}$ PBE), with Fermi--Dirac occupations ($0.005$ Ry). Frequencies are expressed as equivalent temperatures. These are isotropic Allen--Dynes estimates with computed second moments, not Eliashberg solutions. Experimental $\mathrm{MgB_2}$ has $T_c\simeq39$ K. Kohn-anomaly, $q$-grid and broadening sensitivities are discussed in the text.",
    label="tab:pairing",
)

# Table S1
elec_labels = {
    "LiMgAlO2B2_S2": r"$\mathrm{LiMgAlO_2B_2}$--S2",
    "Li2AlO2B2_S2": r"$\mathrm{Li_2AlO_2B_2}$--S2",
    "ref_MgB2": r"$\mathrm{MgB_2}$ reference",
}
rows = []
for tag in ["LiMgAlO2B2_S2", "Li2AlO2B2_S2", "ref_MgB2"]:
    d = E[tag]
    rows.append(
        [
            elec_labels[tag],
            r"$" + r"\times".join(map(str, d["mesh"])) + "$",
            str(len(d["bands_eV"])),
            f"{100*d['B_pxpy_fraction_of_total_DOS']:.2f}",
            f"{100*d['B_pxpy_fraction_of_projected_DOS']:.2f}",
        ]
    )
table(
    "S1_electronic",
    r"Electronic grids and same-protocol orbital fractions at $E_F$.",
    [
        "System",
        r"$k$ mesh",
        "Bands",
        r"B $p_x+p_y$/total (\%)",
        r"B $p_x+p_y$/projected (\%)",
    ],
    rows,
    "Ycccc",
    r"PBE-SSSP, 60/480 Ry, SCF occupations: Fermi--Dirac 0.005 Ry. All paths have 169 points. Atomic projections use a Gaussian width of 0.12 eV and energy step of 0.025 eV; both spin channels are included ($N(E_F)=0.2580$ states eV$^{-1}$ spin$^{-1}$ cell$^{-1}$ for $\mathrm{LiMgAlO_2B_2}$--S2). On the same $18\times18\times8$ mesh at $0.015$ Ry Fermi--Dirac width ($N_{\rm tot}=0.2602$ states eV$^{-1}$ spin$^{-1}$ cell$^{-1}$), individual Fermi-sheet shares are Band 12 ($A$-pockets): $16.10\%$, Band 13 ($\Gamma$--A $\sigma$ cylinder): $41.85\%$, and Band 14 ($K$--$H$ $\pi$ sheets): $42.04\%$; an earlier $83.89\%$ figure summed Bands 13 and 14 rather than pure $\sigma$ states.",
)

# Table S2
rows = []
lattice = []
structured = {}
for setup in ["PBE_SSSP", "PBEsol_ONCVPSP"]:
    at = read(ROOT / "structures" / f"LiMgAlO2B2_S2_P3m1_{setup}.cif")
    ds = spglib.get_symmetry_dataset(
        (at.cell.array, at.get_scaled_positions(), at.numbers), symprec=1e-4
    )
    assert ds.number == 156
    lattice.append(
        f"{setup.replace('_','-')}: $a={at.cell.lengths()[0]:.6f}$ "
        + r"\AA, "
        + f"$c={at.cell.lengths()[2]:.6f}$ "
        + r"\AA"
    )
    atomrows = []
    for i, (el, xyz) in enumerate(zip(at.symbols, at.get_scaled_positions())):
        xy = xyz[:2]
        sites = np.array([[0, 0], [1 / 3, 2 / 3], [2 / 3, 1 / 3]])
        ind = np.argmin(np.linalg.norm(sites - xy, axis=1))
        assert np.linalg.norm(sites[ind] - xy) < 1e-5
        wy = "1" + "abc"[ind]
        atomrows.append(dict(atom=str(el), wyckoff=wy, fractional=xyz.tolist()))
        rows.append(
            [
                setup.split("_")[0] if i == 0 else "",
                str(el),
                f"${wy}$",
                *[f"{x:.7f}" for x in xyz],
            ]
        )
    structured[setup] = dict(
        space_group=156, cell_ang=at.cell.array.tolist(), atoms=atomrows
    )
table(
    "S2_structure",
    r"Crystal coordinates of the ordered $\mathrm{LiMgAlO_2B_2}$--S2 candidate.",
    ["Setup", "Atom", "Site", "$x$", "$y$", "$z$"],
    rows,
    "Yccccc",
    "; ".join(lattice)
    + r". Both cells have $\alpha=\beta=90^\circ$, $\gamma=120^\circ$ ($P3m1$, No. 156). Coordinates retain the CIF origin: $1a=(0,0,z)$, $1b=(1/3,2/3,z)$, $1c=(2/3,1/3,z)$. An automatic origin shift can cyclically relabel these sites; labels here refer specifically to the displayed coordinates. Occupancies are unity.",
)
(ROOT / "data/crystal_coordinates_v11.json").write_text(
    json.dumps(structured, indent=2) + "\n"
)

# Table S3
rows = []
for k in keys:
    rows.append(
        [labels[k]]
        + [
            f"{P['systems'][k]['by_sigma']['0.015']['Tc_K'][f'{m:.2f}']:.2f}"
            for m in np.arange(0.10, 0.161, 0.01)
        ]
    )
table(
    "S3_mu",
    "Coulomb-pseudopotential sensitivity of isotropic Allen--Dynes estimates (K).",
    ["System"] + [f"{m:.2f}" for m in np.arange(0.10, 0.161, 0.01)],
    rows,
    "Yccccccc",
    r"Column headings are $\mu^*$. The $\mathrm{Li_2AlO_2B_2}$--S2 row is a coarse-grid diagnostic of an unstable structure and must not be interpreted as a viable superconducting transition. All rows use $\sigma=0.015$ Ry. No error bars are implied.",
)

# Table S4: Eigenvector-matched Gamma optical modes across 12x12x4 and 9x9x4 Sternheimer SCF grids
rows = []
for m in K["gamma_eigenvector_matched_modes"]:
    irrep_tex = f"${m['irrep']}$"
    rows.append(
        [
            m["mode_12x12x4"],
            irrep_tex,
            f"{m['freq_12x12x4_cm1']:.2f}",
            f"{m['lambda_gamma_12x12x4']:.4f}",
            m["matched_mode_9x9x4"],
            f"{m['freq_9x9x4_cm1']:.2f}",
            f"{m['lambda_gamma_9x9x4']:.4f}",
            f"{m['subspace_overlap']:.4f}",
        ]
    )
table(
    "S4_gamma",
    r"Eigenvector-matched $\Gamma$ optical modes of $\mathrm{LiMgAlO_2B_2}$--S2 across $12\times12\times4$ and $9\times9\times4$ Sternheimer SCF meshes.",
    [
        r"$\nu_{12}$",
        "Irrep",
        r"$\omega_{12}$ (cm$^{-1}$)",
        r"$\lambda_{\Gamma\nu}^{(12)}$",
        r"$\nu_9$",
        r"$\omega_9$ (cm$^{-1}$)",
        r"$\lambda_{\Gamma\nu}^{(9)}$",
        "Overlap",
    ],
    rows,
    "cccccccY",
    r"Both PBE-SSSP calculations use crystal ASR, Fermi--Dirac SCF occupations ($0.005$ Ry) and EPC broadening $\sigma=0.015$ Ry. Columns $\nu_{12},\omega_{12},\lambda_{\Gamma\nu}^{(12)}$ are from the $12\times12\times4$ \texttt{simple}-EPC run; $\nu_9,\omega_9,\lambda_{\Gamma\nu}^{(9)}$ are from the $\Gamma$ point of the $3\times3\times2$ run ($9\times9\times4$ Sternheimer SCF, $18\times18\times8$ EPC interpolation). Overlap denotes mass-weighted polarization-subspace projection $|\langle\mathbf e_{\nu_{12}}|\mathbf P_{\nu_9}\mathbf e_{\nu_{12}}\rangle|$ (summed over degenerate $E$ partners). Modes 17--18 ($\omega_{12}=489.78$ cm$^{-1}$) and 20--21 ($\omega_9=830.00$ cm$^{-1}$) are the same in-plane B--B bond-stretching $E$ doublet ($0.9964$ overlap), shifted by Kohn-anomaly screening on the small $k_F\approx0.096\,b_1$ $\sigma$ sheet. Under $C_{3v}$ symmetry, all $A_1$ and $E$ optical modes are symmetry-permitted in both Raman and IR; observability in a metal remains subject to carrier screening.",
)

# Table S5
rows = []
for p in H["pool"]:
    if set(p["composition"]) <= set(["Li", "Mg", "Al", "O", "B"]):
        rows.append(
            [
                r"\texttt{" + p["tag"].replace("_", r"\_") + "}",
                chem_formula(p["composition"]),
                p["nat"],
                f"{p['F_cell_Ha']:.8f}",
                f"{p['E_Ha_per_atom']:.8f}",
            ]
        )
assert len(rows) == 27
table(
    "S5_hull",
    "Composition-compatible Li--Mg--Al--O--B reference energies (strict lower-bound pool).",
    [
        "Archive entry",
        "Cell formula",
        "$N$",
        r"$F_{\rm cell}$ (Ha)",
        "$F/N$ (Ha/atom)",
    ],
    rows,
    "Ycrrr",
    r"The exported JSON contains 38 entries; 11 containing elements outside Li--Mg--Al--O--B are excluded by composition conservation. Linear programming over a finite pool yields a strict mathematical lower bound on the true convex-hull distance ($E_{\rm hull}^{\rm true}\ge134.13$ meV atom$^{-1}$); adding untested experimental phases such as $\mathrm{Al_4B_2O_9}$, $\mathrm{Al_{18}B_4O_{33}}$, $\mathrm{Mg_2B_2O_5}$ or $\mathrm{Li_2B_4O_7}$ can only leave $E_{\rm hull}$ unchanged or increase it. Candidate energies and weights are reproduced by \texttt{reproduce\_hull\_v11.py}.",
)

def fmt_math_signed(val, fmt):
    s = format(val, fmt)
    return f"${s}$"


# Table S6: Disorder and 2x2x1 defect supercell summary
M = H["mix50"]
DP = K["defect_supercell_provenance"]
defs = DP["defects"]
rows = [
    [r"50/50 Li/Mg exchange minus ordered ($2\times1\times1$)", fmt_math_signed(M["energy_difference_meV_atom"], ".3f"), r"meV atom$^{-1}$"],
    [r"Ordered / mixed matched DOS per $\mathrm{B_2}$ ($6\times12\times4$)", f"{M['ordered_matched_N_EF_per_B2']:.5f} / {M['N_EF_per_B2']:.5f}", r"states eV$^{-1}$ spin$^{-1}$"],
    ["Mixed / ordered matched DOS ratio", f"{M['matched_DOS_ratio']:.5f}", "dimensionless"],
    [r"50/50 mixed-cell max force / pressure / $\Gamma$ phonons", f"{M['max_force_ev_ang']:.5f} / {fmt_math_signed(M['pressure_kbar'], '.2f')}", r"eV \AA$^{-1}$ / kbar; $\Gamma$ ph incomplete"],
    [r"Pristine $2\times2\times1$ defect reference ($3\times3\times2$ $k$)", fmt_math_signed(DP["pristine_2x2x1_F_Ha"], ".8f"), f"Ha (28 atoms; DOS {DP['pristine_2x2x1_dos_Ef_per_B2']:.4f})"],
    [r"Neutral $V_{\mathrm O1}$ formation energy (O-poor / O-rich)", f"{fmt_math_signed(defs['V_O1_vacancy']['Ef_O_poor_eV'], '+.3f')} / {fmt_math_signed(defs['V_O1_vacancy']['Ef_O_rich_eV'], '+.3f')}", f"eV (12.5\\% O site; DOS {defs['V_O1_vacancy']['dos_Ef_per_B2']:.4f})"],
    [r"Neutral $V_{\mathrm O2}$ formation energy (O-poor / O-rich)", f"{fmt_math_signed(defs['V_O2_vacancy']['Ef_O_poor_eV'], '+.3f')} / {fmt_math_signed(defs['V_O2_vacancy']['Ef_O_rich_eV'], '+.3f')}", f"eV (12.5\\% O site; DOS {defs['V_O2_vacancy']['dos_Ef_per_B2']:.4f})"],
    [r"Neutral $V_{\mathrm{Li}}$ vacancy (Li-rich metallic Li limit)", fmt_math_signed(defs["V_Li_vacancy"]["Ef_O_poor_eV"], "+.3f"), f"eV (27 atoms; DOS {defs['V_Li_vacancy']['dos_Ef_per_B2']:.4f})"],
    [r"$\mathrm{Li\leftrightarrow Al}$ antisite pair ($2\times2\times1$)", fmt_math_signed(defs["antisite_Li_Al"]["Ef_O_poor_eV"], "+.3f"), f"eV (DOS {defs['antisite_Li_Al']['dos_Ef_per_B2']:.4f}, $-16.7\\%$ vs. pristine)"],
    [r"$\mathrm{Li\leftrightarrow Mg}$ antisite pair ($2\times2\times1$)", fmt_math_signed(defs["antisite_Li_Mg"]["Ef_O_poor_eV"], "+.3f"), f"eV (DOS {defs['antisite_Li_Mg']['dos_Ef_per_B2']:.4f}, $+18.7\\%$ vs. pristine)"],
]
table(
    "S6_disorder",
    r"Cation-exchange and $2\times2\times1$ defect-supercell energetics for $\mathrm{LiMgAlO_2B_2}$--S2.",
    ["Quantity", "Value", "Unit / note"],
    rows,
    "Ycc",
    r"The periodic 50/50 exchange comparison uses separately relaxed $2\times1\times1$ cells and identical $6\times12\times4$ Fermi--Dirac ($0.015$ Ry) DOS evaluation; its 42-perturbation $\Gamma$ phonon run stopped at the wall-time limit and remains unresolved. Point-defect and antisite relaxations use fixed-cell $2\times2\times1$ supercells (28 atoms pristine, $3\times3\times2$ $k$ mesh equivalent to $6\times6\times2$ primitive, Fermi--Dirac $0.005$ Ry, PBE-SSSP 60/480 Ry; DOS per $\mathrm{B_2}$ spin$^{-1}$ eV$^{-1}$ reflects this coarse supercell mesh, which misses the $k_F\approx0.096\,b_1$ $\sigma$ cylinder). Oxygen chemical potentials span $\mu_{\mathrm O}^{\rm O\text{-}rich}=\frac{1}{2}E(\mathrm O_2)=-20.761508$ Ha and $\mu_{\mathrm O}^{\rm O\text{-}poor}=E(\mathrm{Li_2O})-2E(\mathrm{Li})=-20.964397$ Ha ($\Delta\mu_{\mathrm O}=-5.521$ eV; at the $\mathrm{Al/Al_2O_3}$ reduction boundary $\Delta\mu_{\mathrm O}=-4.966$ eV, $E_f(V_{\mathrm O1},V_{\mathrm O2})=+1.143/+1.556$ eV). $V_{\mathrm{Li}}$ is referenced to bcc Li and decreases under Li-poor/oxidizing conditions.",
)

# Table S7: LLM and harness provenance with both wall-hours and core-hours
p1 = COMP["phase_comparison"]["Phase_I_Pre_v6_R001_R379"]
p2 = COMP["phase_comparison"]["Phase_II_v6_R380_T387"]
table(
    "S7_models",
    "LLM and harness provenance: observational workload history, not controlled model benchmarking.",
    ["Phase", "Recorded identifier", "Harness, parallelism and workload"],
    [
        [
            "I",
            r"\texttt{GPT-Astra6}",
            f"Early Codex single-MPI harness; {p1['runs']} archived jobs, {p1['wall_hours']:.3f} wall-h ({p1['core_hours']:.3f} core-h).",
        ],
        [
            "II",
            r"\texttt{Gemini 4 Carbon} / \texttt{Gemini 4 Neon}",
            f"Cindy + strategy v6, four-MPI $k$-pools; {p2['runs']} jobs, {p2['wall_hours']:.3f} wall-h ({p2['core_hours']:.3f} core-h).",
        ],
        [
            "Revision",
            "Session-recorded GPT / Gemini execution",
            r"Supplementary SCF, full-path bands, L\"owdin projections, figure/audit scripts and manuscript revision; excluded from the frozen 765-job ledger.",
        ],
    ],
    "cL{4.0cm}Y",
    r"Phase II reduced wall-clock time via four-MPI parallelism while consuming 72.5\% more estimated CPU core-hours than Phase I. Names reproduce environment labels rather than immutable provider model snapshots. A complete verbatim prompt--response corpus is unavailable; all scientific claims rest on deterministic DFT/DFPT outputs.",
)

# Table S8: Direct phonon minima AND Kohn-sensitive B-B E doublet comparison
rows = [
    [r"$\Gamma$ lowest optical", "115.11 (113.66)", "94.79", "103.36 / 101.75", "67.26"],
    [r"$q=(1/3,0,0)$ min", "156.95", "165.01", "132.80", "106.03"],
    ["$K$ min", "236.36", "251.31", "275.48", "284.00"],
    ["$M$ min (direct)", "180.74", "190.42", "$-257.80$", "Not run"],
    ["$A$ min (direct / grid)", "62.58 / 62.97", "47.97", "81.76", "$-31.32$"],
    [r"$(1/3,0,1/2)$ min", "156.21", "Not run", "Not run", "Not run"],
    ["$H$ min", "235.09", "Not run", "Not run", "Not run"],
    [r"$\Gamma$ B--B $E$ doublet", r"830.00 [$9\times9\times4$] / 489.78 [$12\times12\times4$]", r"840.78 [$9\times9\times3$]", "840.46", "Not run"],
    [r"$A$ B--B $E$ doublet", r"830.11 [$9\times9\times4$] / 631.52 [$8\times8\times4$]", r"595.83 [$8\times8\times4$]", "550.42 [direct]", "680.58 [direct]"],
]
table(
    "S8_direct",
    r"Selected direct DFPT phonon minima and $\Gamma/A$ B--B $E$-mode Kohn-anomaly frequencies (cm$^{-1}$).",
    [
        "Point / branch",
        "LiMg PBE",
        "LiMg PBEsol",
        r"$\mathrm{Li_2}$ PBE",
        r"$\mathrm{Li_2}$ PBEsol",
    ],
    rows,
    "Ycccc",
    r"At $\Gamma$, acoustic translational modes are excluded. Bracketed meshes in the last two rows denote the Sternheimer linear-response $k$ grids: all non-bond-stretching optical branches stay within $\le11$ cm$^{-1}$ across grids, whereas the in-plane B--B $E$ doublet softens strongly when the coarse $k$ mesh samples near $k_F\approx0.096\,b_1$ (Table S4). Direct $M/A$ checks must not be replaced by $3\times3\times1$ interpolation.",
)
print("Generated main Table 1 and Supplementary Tables S1-S8.")
