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
| Native spectral λ | 0.7644 from 500-bin tetrahedron integration versus direct-star 0.8021; no rescaling conceals the difference. |
| Competing phases | 38 exported entries, 27 composition-compatible with Li–Mg–Al–O–B; the pool is not exhaustive. |
| Periodic 50/50 Li/Mg exchange | Matched DOS ratio 0.90467 and energy change −4.36 meV/atom. Gamma phonons remain incomplete. |
| Two-band model | Constrained phenomenological sensitivity only; not an anisotropic Eliashberg solution or a calibrated primary prediction. |
| Atomic mode participation | Describes coupled atomic motion; does not establish exact elemental EPC or isotope exponents. |
| Model/harness history | Observational record; changing model and harness together does not isolate a model-performance effect. |

Further work is needed on joint k/q/broadening convergence, mixed-cell phonons, disorder EPC/scattering, anisotropic pairing, mass derivatives, anharmonicity and additional competing phases. The Li₂ analogue is a negative control because direct M/A tests find unstable modes.

## Reproduce the v1.1 analyses and figures

Use Python with NumPy, SciPy, ASE, spglib, Matplotlib, scikit-image and CairoSVG (with Cairo). Numerical source arrays and raw text/XML inputs are supplied; large wavefunctions are not required for plotting. The checked-in structure SVG is converted by CairoSVG during the standard figure run; its editable renderer can also regenerate it using Node.js built-ins as described in the visualization notes.

```bash
python scripts/reproduce_electronic_v11.py
python scripts/reproduce_pairing_v11.py
python scripts/reproduce_hull_v11.py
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
