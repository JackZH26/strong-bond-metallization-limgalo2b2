# From strong-bond metallization to LiMgAlO₂B₂

Mechanistic LLM and lightweight DFT co-design of polar aluminum-oxyboride superconductor candidates.

**Jian Zhou — Principal Investigator, [JZ Institute of Science](https://jzis.org/) — jack@jzis.org**

This repository accompanies a theoretical materials-design study performed on an M4 Pro Mac mini. It combines Tao Xiang's strong-bond electron metallization principle with mechanism-constrained LLM proposals, reproducible Quantum ESPRESSO calculations, negative controls and bounded desktop computation. JZ Institute of Science is the author's research affiliation; its website is linked above.

## Explore the crystal in 3D

**[Open the interactive LiMgAlO₂B₂–S2 model →](https://jackzh26.github.io/strong-bond-metallization-limgalo2b2/)**

[![Interactive crystal model preview: open the live model to rotate, inspect atoms and use all controls](visualizations/crystal_v11/preview.png)](https://jackzh26.github.io/strong-bond-metallization-limgalo2b2/)

Click the preview to use the live model. All original controls are available: **Layered 3D view · Side view · B honeycomb · 2 × 2 × 1 · AlO6 polyhedra · Cell boundaries · Element labels · Rotate · Light / dark · Export SVG · Export PNG · Paper figure**. Drag to rotate, scroll or pinch to zoom, and select an atom to inspect its archived coordinates and neighbor distances.

GitHub READMEs display a linked preview; the interactive controls run on this repository's GitHub Pages site. [Download the self-contained offline HTML](https://raw.githubusercontent.com/JackZH26/strong-bond-metallization-limgalo2b2/main/visualizations/crystal_v11/LiMgAlO2B2_S2.html) · [Geometry and rendering notes](visualizations/crystal_v11/README.md).

## Explore the Fermi surfaces

**[Open the interactive six-panel Fermi-surface comparison →](https://jackzh26.github.io/strong-bond-metallization-limgalo2b2/fermi/)**

[![Shaded, coordinate-preserving Fermi surfaces of LiMgAlO2B2-S2 and MgB2: open the interactive comparison](figures/v11/Fig4_fermi_surfaces.png)](https://jackzh26.github.io/strong-bond-metallization-limgalo2b2/fermi/)

Rotate the six panels together or independently, inspect the top and side views, toggle the Brillouin zone or actual triangle mesh, and export the publication figure. The original eigenvalues, Fermi level, interpolation and clipped surface polygons are preserved. Colors identify bands, not orbital purity or superconducting gaps. [Geometry verification and rendering notes](visualizations/fermi_v11/README.md) · [Offline HTML](visualizations/fermi_v11/Fermi_surfaces_v11.html).

## Current manuscript: v1.1 review draft

- [Main PDF](manuscript/manuscript_v11_scientific_reports.pdf): seven figures and one table.
- [Supplementary PDF](manuscript/supplementary_v11_scientific_reports.pdf): eleven figures and eight tables.
- [Editable LaTeX and build instructions](manuscript/latex/README_v11.md).
- [Figure-by-figure audit against Hussain et al.](manuscript/FIGURE_AUDIT_v11.md).
- [Publication figures, 450–600 dpi previews and source hashes](figures/v11/).
- [Interactive 3D crystal model](https://jackzh26.github.io/strong-bond-metallization-limgalo2b2/) — rotate, inspect sites and export views online; the offline HTML is also available above.

![Coordinate-exact layered crystal structure](figures/v11/Fig2_structure.png)
![Electronic bands and actual atomic-orbital projections](figures/v11/Fig3_electronic.png)
![Phonons, projected phonon DOS, Eliashberg spectrum and cumulative coupling](figures/v11/Fig5_phonon_epc.png)

The ordered LiMgAlO₂B₂–S2 candidate has a polar P3m1 structure and substantial B in-plane orbital character at the Fermi level. At the stated PBE settings, direct mode sums give λ = 0.8021, ωlog = 860.2 K and isotropic Allen–Dynes Tc = 42.31/34.03 K at μ* = 0.10/0.13. These are **conditional harmonic estimates**, not rigorous bounds or an experimental discovery. Electronic broadening and phonon interpolation remain sensitive. Its finite-reference-pool distance is +134.13 meV/atom; synthesis and actual superconductivity are unverified.

The revision adds genuine `projwfc.x` PDOS, complete-path bands and eigenvalue-derived Fermi surfaces for the candidate, MgB₂ and the unstable Li₂ counterpart. It corrects several earlier interpretations:

| Quantity | Current interpretation |
|---|---|
| B px+py / total DOS at EF | 55.88% for LiMg; 38.77% for MgB₂ with the same projection convention. The legacy 83.89% selected-band fraction is different. |
| Polar C3v Fermi topology | Symmetry-allowed σ–interlayer avoided crossings (0.082–0.094 eV near EF) gap one Γ-centered cylinder near kz = 0 into closed 3D A-centered pockets (Band 12, 16.1% of N(EF)), alongside one Γ–A σ cylinder (Band 13, 41.9%) and six K–H π sheets (Band 14, 42.0%); the legacy 83.89% sum grouped Bands 13 and 14. |
| Γ/A B–B E Kohn anomaly | Eigenvector-matched (0.9964 overlap) B–B bond-stretching E doublet shifts from 830.0 cm⁻¹ (9×9×4 Sternheimer SCF) to 489.8 cm⁻¹ (12×12×4) at Γ and 631.5 cm⁻¹ (8×8×4) at A due to small-kF (0.096 b1 along Γ–M; 0.078 b1 along Γ–K) screening, with non-adiabatic dynamical screening active below qNA ≈ 0.018–0.031 b1. |
| Native spectral λ & 2kF phase space | 0.7644 from 500-bin tetrahedron integration versus direct-star 0.8021 (unrescaled); q = (1/3,0,qz) stars carry zero coupling because 2kF ≈ 0.192 b1 < 1/3 b1 (~13.3% 2D BZ disk area), while q = 0, A double Gaussians scale as 1/σ. |
| Competing phases & defects | Strict lower-bound LP distance Ehull ≥ +134.13 meV/atom over 27 Li–Mg–Al–O–B entries; 2×2×1 defect cells give positive VO (+0.59 to +6.52 eV; ≥ +1.14 eV at Al/Al2O3 reduction) and Li-rich VLi (+1.71 eV), whereas Li/Mg (−0.133 eV, +18.7% supercell DOS) and Li/Al (−0.121 eV, −16.7% supercell DOS) antisites are exothermic. |
| Periodic 50/50 Li/Mg exchange | Matched DOS ratio 0.90467 and energy change −4.36 meV/atom; enthalpy, configurational entropy and thin-film electrostatics favor centrosymmetric-average mixing across B₂. Gamma phonons remain incomplete. |
| Two-band model | Constrained phenomenological sensitivity using genuine Band-13 σ-cylinder weight f = 0.4185 (and Band 12+13 f = 0.5796); not an anisotropic Eliashberg solution or a calibrated primary prediction. |
| Atomic mode participation | Both Cartesian |u|² (67.3% B, 20.1% Li) and mass-weighted |e|² (68.7% B, 15.0% Li) place >91% of Li-coupled motion in 400–600 cm⁻¹; neither gives exact isotope exponents. |
| Model/harness history | Observational record (Phase I: 92.65 wall-h / 92.65 core-h on 1 MPI; Phase II: 39.96 wall-h / 159.80 core-h on 4 MPI); changing model and harness together does not isolate LLM capability. |

Further work is needed on joint k/q/broadening convergence, mixed-cell phonons, disorder EPC/scattering, anisotropic pairing, mass derivatives, anharmonicity and additional competing phases. The Li₂ analogue is a negative control because direct M/A tests find unstable modes.

## Reproduce the v1.1 analyses and figures

Use Python with NumPy, SciPy, ASE, spglib, Matplotlib, scikit-image and CairoSVG (with Cairo). Numerical source arrays and raw text/XML inputs are supplied; large wavefunctions are not required for plotting. The checked-in structure SVG is converted by CairoSVG during the standard figure run; its editable renderer can also regenerate it using Node.js built-ins as described in the visualization notes.

```bash
python scripts/reproduce_electronic_v11.py
python scripts/reproduce_pairing_v11.py
python scripts/reproduce_hull_v11.py
python scripts/reproduce_kohn_and_defects_v11.py
python scripts/generate_tables_v11.py
python scripts/generate_figures_v11.py
python scripts/verify_v11.py
python scripts/verify_frozen_data.py
```

To regenerate native phonon interpolation, place QE 7.5 `q2r.x` and `matdyn.x` on `PATH`, or set `QE_BIN` to their directory, then run `python scripts/reproduce_spectra_v11.py`. Six broadenings are explicitly specified; missing broadening files are not fabricated. Figure captions state grids, kernels, spin normalization and the limits of interpolation.

See [DATA_DICTIONARY.md](DATA_DICTIONARY.md) for dataset meanings. Each figure's source files and SHA-256 hashes are listed in [the figure manifest](figures/v11/manifest.json). Only private filesystem location strings are normalized in new raw outputs; the normalization receipt records received and distributed hashes.

## Original archival release

[![v1.0 DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24770794.svg)](https://doi.org/10.5281/zenodo.24770794)

The immutable **v1.0.0** release is archived at [Zenodo DOI 10.5281/zenodo.24770794](https://doi.org/10.5281/zenodo.24770794); the concept DOI is [10.5281/zenodo.24770793](https://doi.org/10.5281/zenodo.24770793). That DOI does **not** archive the subsequent v1.1 additions. The original manuscript, source datasets and [original overview](manuscript/archive/README_v1.0.md) remain historical records. Some numerical interpretations in them are superseded by the v1.1 audit. The legacy verifier checks preservation of those records, not validity of superseded claims.

For the archived dataset, use [CITATION.cff](CITATION.cff). When using v1.1 additions, identify the repository commit and manuscript version as well. Code is MIT-licensed and data/text are CC BY 4.0; see [LICENSE](LICENSE).
