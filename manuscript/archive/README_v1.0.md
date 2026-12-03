# From Strong-Bond Metallization to $\mathrm{LiMgAlO_2B_2}$

**Mechanistic Large Language Model and Lightweight DFT Co-Design of Polar Aluminum-Oxyboride Superconductor Candidates**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24770794.svg)](https://doi.org/10.5281/zenodo.24770794)
[![Target Journal: Scientific Reports](https://img.shields.io/badge/Target_Journal-Scientific_Reports-1f4e79.svg)](./manuscript/manuscript_v1_scientific_reports.md)
[![Institute: JZIS](https://img.shields.io/badge/Institute-JZIS_(jzis.org)-7e6148.svg)](https://jzis.org/)
[![Data Snapshot: Frozen v1.0.0](https://img.shields.io/badge/Frozen_Snapshot-v1.0.0_(2026--12--03)-00a087.svg)](./SHA256SUMS)
[![Data & Text License: CC BY 4.0](https://img.shields.io/badge/Data_%26_Text-CC_BY_4.0-4dbbd5.svg)](./LICENSE)
[![Code License: MIT](https://img.shields.io/badge/Scripts-MIT-3c5488.svg)](./LICENSE)
[![Zero-Dependency Verification](https://img.shields.io/badge/Verification-Python_Stdlib_Only-e69f00.svg)](#instant-zero-dependency-verification)

---

## Overview

This public archival repository freezes all primary datasets, relaxed crystal structures (CIF), Quantum ESPRESSO v7.5 reference inputs, sanitized desktop compute logs, transferable closed-loop agent protocols, publication-grade Nature-style figures, zero-dependency verification scripts, and the v1.0 *Scientific Reports* manuscript and Supplementary Information for our pure-theory superconductor discovery study.

Inspired by Academician **Tao Xiang's** physical design principle of **strong-bond electron metallization** (*Acta Phys. Sin.* **74**, 077403, 2025), we demonstrate a proxy-free, transferable closed-loop methodology (**physical principle $\rightarrow$ mechanistic LLM hypothesis $\rightarrow$ lightweight DFT/DFPT falsification $\rightarrow$ cross-route pivoting**) executed end-to-end on a **single consumer desktop workstation (Apple M4 Pro Mac mini, 14 CPU cores, 48 GiB unified memory)**. Across **765 SHA-256-verified Quantum ESPRESSO calculations** (`132.61` wall-hours; `252.45` estimated core-hours over 18 days), we systematically map four quantitative physical barriers preventing direct metallization of wide-gap Al–O networks (Route A), pivot to rigid polar $[\mathrm{AlO_2}]^-$ oxide spacers (Route B), and discover the five-database-novel polar hexagonal family **`P3m1-S2`** (`#156`), culminating in the independent cross-functional and 3D dynamical verification of **`LiMgAlO2B2-S2`**.

> **Scientific Scope Statement:** This release archives a **pure theoretical first-principles discovery milestone** (`GOAL.md` v5: `tier3 = 1, tier2 = 1, tier1 = 2, discovery_goal_met = true`). Actual thin-film synthesis, superconducting critical temperature ($T_c$), and bulk superconducting attribution remain open questions requiring independent experimental verification.

---

## Key Scientific & Methodological Highlights

<p align="center">
  <img src="./figures/Fig1_paradigm_and_workflow.png" alt="Closed-loop strong-bond-metallization LLM-DFT methodology and 765-run desktop compute audit" width="96%"/>
</p>

### 1. Transferable Desktop Closed-Loop Paradigm (Proxy-Free, 765 Verified Runs)
- **No ML potentials or ML $T_c$ surrogates**: General-purpose LLMs operate strictly within explicit chemical-bond constraints (`GOAL.md` v5) and an anti-fabrication governance harness (`Strategy v6 / engine_v6`) to propose mechanisms, competing explanations, and cross-route pivots; every energy, phonon, hull, and electron–phonon quantity is computed natively by Quantum ESPRESSO v7.5.
- **Transparent operational audit**: Documents the full progression from Phase I (`R001–R379`, 14 days, `GPT-Astra6` + early single-core Codex harness: 344 runs / 92.65 wall-hours, 71.3% zero-DFT churn in `R300–R379`, `0/0/0` tiers) to Phase II (`R380–T387`, ~3.5 days, `Gemini 4 Carbon / Gemini 4 Neon` + Cindy remote-agent harness + `4-MPI` `engine_v6`: 421 runs including 42 `ph.x` DFPT runs in 39.96 wall-hours, sequentially closing Tier-1, 6-track screening, Tier-2, and Tier-3), while explicitly noting model/harness co-variation.

### 2. Core Material Output: Polar Hexagonal $\mathrm{LiMgAlO_2B_2\text{-}S2}$ (`P3m1 #156`, Tier-3)

| Property / Verification Metric | `LiMgAlO2B2-S2` (Tier-3) | `Li2AlO2B2-S2` (Tier-2, Held) | `ref_MgB2` (Anchor) |
| :--- | :---: | :---: | :---: |
| **Five-database originality audit** | `0` exact hits | `0` exact hits | Positive control hit |
| **Lattice $a / c$ (PBE-SSSP \| PBEsol-ONCV)** | `2.9831 / 8.5408 Å` \| `2.9666 / 8.4709 Å` | `2.8983 / 8.7464 Å` \| `2.8815 / 8.6729 Å` | `3.081 / 3.521 Å` |
| **Direct high-symmetry DFPT (`PBE` & `PBEsol`)** | **`10/10` positive** (`+48` to `+251 cm⁻¹`) | **Falsified**: $M=-257.8$, $A_{\text{PBEsol}}=-31.3\text{ cm}^{-1}$ | All positive |
| **Interpolated full-BZ negative modes** | **`0 / 14,007`** (3D `24×24×12`, $\min=0.00$) | `12 / 9,429` (`PBEsol`) | `0 / 2,745` |
| **2D $\sigma$ cylinder ($\Gamma\to A$) & $f_\sigma$** | $\Delta E_{k_z}=0.0003\text{ eV}$; **`83.9% / 83.3%`** | $\Delta E_{k_z}=0.0001\text{ eV}$ (`+1.895 eV`) | $0.372\text{ eV}$; `~43%` lit. |
| **Frozen-$E_{2g}$ deformation potential $D_\sigma$** | **`13.91 eV Å⁻¹`** (`+11.1%` vs `MgB2`) | `16.06 eV Å⁻¹` | `12.52 eV Å⁻¹` |
| **Isostructural $\mathrm{Al\to Ga}$ causal $N(E_F)$ boost** | **`+93.7%` (PBE) \| `+94.6%` (PBEsol)** | `-35.4%` (`+35.5%` $\omega_{\log}$) | N/A |
| **Isotropic $T_c^{\text{AD*}}$ ($\sigma=0.015\text{ Ry}, \mu^*=0.10/0.13$)** | **`42.3 / 34.0 K`** (3D `3×3×2`); `38.9 / 30.8 K` (PBEsol) | `62.1 / 56.1 K`* (diagnostic) | `24.0 / 17.8 K` (PBE) |
| **$\mathrm{MgB_2}$-calibrated two-gap $T_c$ ($\mu^*=0.10\text{–}0.15$)** | **`41.1–55.9 K` (center `49.8 K`)** | *Held at Tier-2* | **`39.0 K`** ($\mu^*=0.12$) |
| **38-phase 0 GPa $E_{\text{hull}}$ & 30 GPa $H_{\text{hull}}$** | `+134.1 meV/at` $\to$ `+200.2 meV/at` | `+177.8 meV/at` $\to$ `+235.6 meV/at` | `0.0 meV/at` |
| **O-vacancy $E_f$ (O-poor / O-rich) & magnetism** | **`+0.59 to +6.52 eV`** (immune); `0.00 μB` | `-0.90 / -0.57 eV` (O-poor); `0.00 μB` | N/A |

<p align="center">
  <img src="./figures/Fig4_epc_twogap_tc_and_isotope.png" alt="Smearing sensitivity, cross-functional Tc matrix, and 3D element-resolved electron-phonon and isotope decomposition" width="96%"/>
</p>

### 3. Five-Dimensional Anti-$\mathrm{MgB_2}$ Experimental Falsification Protocol
1. **Non-equilibrium epitaxy window**: `TiB2(0001)` (`+1.5%` mismatch, `+9.65 meV/atom` strain cost, `+8.1%` $N(E_F)$ boost) or `4H-SiC(0001)` (`+3.0%`) low-temperature atomic-layer MBE/PLD growth (bulk high-pressure sintering explicitly falsified up to 30 GPa).
2. **Zero-overlap low-angle XRD**: Dominant `(001)` peak at **`2θ = 10.36°`** ($d = 8.541\text{ \AA}$, Cu $K\alpha$); neither `MgB2` nor any competing phase has a peak below `18°`.
3. **Polar $C_{3v}$ Raman/IR fingerprints**: Softened broadened $\mathrm{B_2}$ $E$ (`489.8 cm⁻¹`), `MgB2`-forbidden $\mathrm{B_2}$ out-of-plane $A_1$ (`741.3 cm⁻¹`), and polar $[\mathrm{AlO_2}]^-$ modes (`212.0`, `484.5`, `638.4 cm⁻¹`).
4. **Bulk superconducting threshold**: Zero resistance + specific-heat jump + Meissner fraction above `41–45 K`, surpassing the `39 K` `MgB2` ceiling.
5. **`⁶Li/⁷Li` & `¹⁶O/¹⁸O` isotope veto**: 3D `3×3×2` element-resolved coupling (`B 67.3%, Li 20.1%, O 7.0%, Mg 3.9%, Al 1.7%`) predicts $\alpha_{\mathrm{Li}} = 0.077$ (**`+0.5–0.7 K`** shift for $^{7}\mathrm{Li}\to{}^{6}\mathrm{Li}$) and $\alpha_{\mathrm{O}} = 0.027$, whereas pure `MgB2` contains zero Li or O ($\Delta T_c \equiv 0$).

---

## Repository Structure

```text
strong-bond-metallization-limgalo2b2/
├── README.md                              # Archival overview, summary tables, and reproduction guide
├── LICENSE                                # Dual license: CC-BY-4.0 (data/text) + MIT (scripts)
├── CITATION.cff                           # Machine-readable citation metadata (GitHub & Zenodo)
├── .zenodo.json                           # Automated Zenodo release metadata
├── DATA_DICTIONARY.md                     # Complete schema for every frozen file
├── SHA256SUMS                             # Cryptographic checksums for all archived files
├── manuscript/
│   ├── manuscript_v1_scientific_reports.md    # v1.0 Scientific Reports manuscript (English)
│   ├── manuscript_v1_scientific_reports.pdf   # Compiled Scientific Reports PDF (13 pages, wlscirep)
│   ├── supplementary_information_v1.md        # Supplementary Notes S1–S4 & Tables S1–S5
│   ├── supplementary_v1_scientific_reports.pdf # Compiled separate Supplementary Information PDF (4 pages)
│   └── latex/                                 # Complete Scientific Reports LaTeX sources, .bbl & vector PDF figures
├── structures/                            # 7 relaxed reproducible CIF structures (PBE & PBEsol)
├── data/                                  # 19 path-sanitized frozen JSON/CSV primary datasets
├── protocols/                             # GOAL.md v5 (English), Strategy v6, design card template
├── scripts/
│   ├── verify_frozen_data.py              # Verifies SHA256SUMS, privacy, English-only & all numbers
│   ├── reproduce_twogap_eliashberg.py     # Reproduces MgB2-calibrated 2x2 two-gap Eliashberg Tc table
│   ├── reproduce_s2_seed_generator.py     # Deterministic P3m1-S2 seed and Ga-control geometry verifier
│   ├── generate_figures.py                # Zero-dependency Nature-standard SVG figure generator
│   └── qe_reference_inputs/               # Clean Quantum ESPRESSO pw.x / ph.x input templates
└── figures/                               # All 6 Nature Portfolio vector SVG + 2400px PNG main figures
```

---

## Instant Zero-Dependency Verification

All verification, modeling, and vector-plotting scripts require only the **Python 3.10+ standard library** (zero third-party packages):

```bash
# 1. Verify SHA-256 checksums, zero host-path leakage, English-only check, and all headline numbers
python3 scripts/verify_frozen_data.py

# 2. Independently reproduce the MgB2-calibrated 2x2 two-gap Eliashberg sensitivity matrix
python3 scripts/reproduce_twogap_eliashberg.py

# 3. Verify deterministic P3m1-S2 prototype and isostructural Ga-control seed geometries
python3 scripts/reproduce_s2_seed_generator.py

# 4. Regenerate all 6 Nature-standard vector SVG figures directly from frozen data/
python3 scripts/generate_figures.py
```

---

## Zenodo Permanent Archive

Release **`v1.0.0`** of this repository is permanently archived on **Zenodo** with full `.zenodo.json`, `CITATION.cff`, `LICENSE`, and `SHA256SUMS` provenance:

- **Version `v1.0.0` DOI:** [10.5281/zenodo.24770794](https://doi.org/10.5281/zenodo.24770794) ([Zenodo record](https://zenodo.org/records/24770794))
- **Concept DOI (all versions):** [10.5281/zenodo.24770793](https://doi.org/10.5281/zenodo.24770793)

---

## About JZ Institute of Science (JZIS)

This research was carried out at the **[JZ Institute of Science (JZIS)](https://jzis.org/)** (Hong Kong, China). JZIS develops open digital infrastructure and AI-assisted computational workflows for superconductivity research—including **SCLib** (Superconductivity Research Library), an evidence-centered platform integrating literature retrieval, transition-temperature ($T_c$) timelines, and structured materials records.

- **Website:** https://jzis.org/
- **Author & Correspondence:** Jian Zhou, Principal Investigator, JZ Institute of Science ([jack@jzis.org](mailto:jack@jzis.org))

---

## Citation

If you use these crystal structures, datasets, verification scripts, or closed-loop protocols, please cite this archival release (`CITATION.cff`) and the accompanying manuscript:

```bibtex
@dataset{zhou2026limgalo2b2,
  author       = {Zhou, Jian},
  title        = {{From Strong-Bond Metallization to LiMgAlO2B2: Frozen First-Principles Dataset, Structures, Protocols, and Verification Scripts (v1.0.0)}},
  year         = {2026},
  month        = dec,
  version      = {1.0.0},
  publisher    = {Zenodo},
  doi          = {10.5281/zenodo.24770794},
  url          = {https://doi.org/10.5281/zenodo.24770794}
}
```

## License

- **Data, Crystal Structures, Figures, Protocols, and Manuscript Text:** [Creative Commons Attribution 4.0 International (CC BY 4.0)](./LICENSE).
- **Verification, Reproduction, and Plotting Scripts (`scripts/`):** [MIT License](./LICENSE).
