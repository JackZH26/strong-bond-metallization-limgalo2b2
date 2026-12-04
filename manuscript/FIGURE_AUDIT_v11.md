# Figure and table audit for v1.1

The reference is Hussain, Probert and colleagues, *Superconductivity in ordered Li–Al–B compounds*, [Scientific Reports](https://www.nature.com/articles/s41598-024-84542-6), including its 15-page supplementary PDF. The audit counts complete numbered figures, not panels. Its main paper contains five figures and one table; its supplement contains ten figures and three tables.

The revised manuscript contains **seven main figures and one main table**, meeting the journal's [eight-display-item limit](https://www.nature.com/srep/author-instructions/submission-guidelines). The supplement contains **eleven figures and eight tables**. Counts reflect this study's evidence and do not attempt to imitate the reference's number of materials. The reference's artwork is not reproduced.

| Reference evidence category | v1.1 location | Source and interpretation |
|---|---|---|
| Main Fig. 1: structure, projection, BZ | Main Fig. 2; Table S2 | Actual PBE and PBEsol CIFs; explicit cell setting and Wyckoff positions |
| Main Fig. 2: composition, energy, DOS, coupling, Tc | Main Figs. 6–7; Figs. S1, S7 | Candidate comparisons and Al/Ga controls; no fabricated continuous composition series |
| Main Fig. 3: bands, total DOS, PDOS | Main Fig. 3; Figs. S3, S5; Table S1 | New actual SCF/path/projwfc calculations for LiMg, MgB2 and Li2 |
| Main Fig. 4: Fermi surfaces | Main Fig. 4 | Eigenvalue isosurfaces from complete symmetry-reconstructed meshes |
| Main Fig. 5: phonons, projected phonon DOS, alpha2F, cumulative lambda | Main Fig. 5; Figs. S4, S6, S8 | Native QE q2r/matdyn output, no fitted or rescaled spectral curves |
| Main Table 1: superconducting parameters | Main Table 1; Table S3 | Computed moments and Allen–Dynes; no falsely labeled Eliashberg result |
| SI Fig. 1: MgB2 Tc benchmark | Main Fig. 6; Table S3 | Isotropic calculation versus measured 39 K, without a transferable correction factor |
| SI Fig. 2: thermodynamic hull | Main Fig. 7; Table S5 | Actual finite pool and reproducible LP; no misleading 2D drawing of a quinary hull |
| SI Figs. 3–4: MgB2 electronic/phonon evidence | Figs. S3–S4 | Same orbital-projection and spectrum conventions as candidate |
| SI Figs. 5–10: other candidates' spectra | Figs. S5–S6 and S8 | Li2 negative control and independent PBEsol check; no unsupported spectra for uncomputed candidates |
| SI Table I: Gamma modes, symmetry, mode coupling, activity | Table S4; Fig. S11 | Actual 12×12×4 Gamma result; local coupling explicitly distinguished from BZ average |
| SI Table II: lattice and structure parameters | Table S2 | All seven atoms, both independent geometries, fractional coordinates and cell constants |
| SI Table III: Coulomb sensitivity | Table S3; Fig. S10 | 0.10–0.16 isotropic sweep; separate constrained two-band scenario |
| Methodological evidence specific to this study | Main Fig. 1; Fig. S2; Table S7 | Historical workload and model/harness provenance, without causal model ranking |
| Disorder and experimental discrimination | Table S6; Figs. S9, S11 | Matched DOS comparison, unresolved phonons, modal participation and structural fingerprints |

## Material corrections made during the audit

- Genuine B px+py fractions of total DOS are 55.88% (LiMg), 38.77% (MgB2) and 66.44% (Li2), using one projection convention. On the 18x18x8 mesh at 0.015 Ry Fermi-Dirac width, individual sheet shares are Band 12 (A-pockets): 16.10%, Band 13 (Gamma-A sigma cylinder): 41.85%, and Band 14 (K-H pi sheets): 42.04%. The old 83.89% sum erroneously grouped Band 13 with Band 14, and is replaced by f = 0.4185 (and f = 0.5796 for Bands 12+13) in the two-band sensitivity exercise (Fig. S10).
- The exported pool has 38 entries, of which 27 are composition-compatible with Li–Mg–Al–O–B. The LiMg finite-pool distance remains 134.13 meV/atom (131.06 to 200.24 meV/atom on the internally matched 22-phase variable-cell compression set across 0–30 GPa). Exhaustiveness and universal convergence of every inherited entry are not claimed.
- The matched mixed/ordered DOS ratio is 0.90467. Both use the same mesh and kernel. Across protocols, per-spin N(EF) varies from 0.1452 (2x2x1 defect supercell, 3x3x2 k-mesh missing the small-kF sigma cylinder) to 0.2580–0.2602 (converged 18x18x8 mesh), 0.3257 (2x1x1 ordered supercell, 6x12x4) and 0.4466 (12x12x4 Marzari-Vanderbilt cold smearing near the 0.094 eV C3v avoided-crossing shoulder). In 2x2x1 defect supercells, neutral VO collapses DOS to ~0.003, whereas isovalent Li/Al (-0.121 eV, DOS 0.1209, -16.7%) and Li/Mg (-0.133 eV, DOS 0.1724, +18.7%) both remain metallic on the coarse supercell mesh.
- Mixed-cell Gamma phonons remain incomplete at the wall-time limit. No positive stability result, disorder EPC or disorder Tc is inferred.
- Native 500-bin spectral integration gives lambda=0.7644 versus direct-star 0.8021. Curves retain their native normalization and the difference is disclosed.
- The primary Tc values use the computed second moment, giving 42.31/36.71/34.03/28.92 K at mu*=0.10/0.12/0.13/0.15. They are conditional estimates, not rigorous lower bounds.
- The two-band scenario enforces positivity, detailed balance and the fixed weighted row sum. It is not an Eliashberg solution or an impurity-scattering calculation.
- Atomic displacement participation is not a unique elemental EPC decomposition. No exact partial isotope exponent or quantum anharmonic robustness is claimed from it.
- Finite q-grid stability is identified as sampled harmonic evidence. Direct Li2 instability is displayed beside the misleading coarse-grid interpolation.
- Eigenvector subspace projection (`scripts/reproduce_kohn_and_defects_v11.py`, `data/kohn_anomaly_and_defects_v11.json`) reconciles the 12x12x4 Gamma B-B E doublet (489.78 cm^-1) in Table S4 / Fig. S11b with the 9x9x4 Sternheimer-SCF Gamma/A B-B E doublet (830.00 / 830.11 cm^-1) in Fig. 5a (0.9964 overlap; <=10.6 cm^-1 shift in all other 16 optical modes), and documents the 2kF ≈ 0.192 b1 kinematic cutoff and q = 0 double-Gaussian 1/sigma scaling.
- Main text and Fig. 3 / Fig. 4 captions accurately identify Band 12 as closed 3D A-centered pockets produced by symmetry-allowed polar C3v sigma-interlayer avoided crossings (0.082-0.094 eV near EF), alongside one Gamma-A cylinder (Band 13) and six K-H sheets (Band 14).
- Both Cartesian displacement norms |u|^2 and mass-weighted polarization norms |e|^2 are displayed in Fig. S9; Phase I vs. Phase II CPU core-hours (92.65 vs. 159.80 core-h) are shown alongside wall-hours in Fig. 1 and Fig. S2; 2x2x1 defect supercell parameters and Springer Nature LLM disclosures are included in Methods.
- Nagamatsu et al.'s 2001 MgB2 experimental discovery is included in the bibliography with corrected capitalization (`39 {K}`).

## Presentation and reproducibility

Figures are 180 mm wide with editable vector text, nominal 7 pt labels, 8 pt bold lowercase panel labels, and an accessible Okabe–Ito-style palette. Line styles and markers supplement color. PDF and SVG are primary; PNG files are 450 dpi, or 600 dpi for Figure 4. Figure 4 embeds high-resolution WebGL surface images while retaining vector labels. The palette follows accessibility guidance, not a claim that Nature mandates a single palette. Refer to the [Nature figure specifications](https://research-figure-guide.nature.com/figures/preparing-figures-our-specifications/).

Every plotted figure has a source-file/hash entry in `figures/v11/manifest.json`. Captions state units, spin normalization, meshes, broadening, interpolation and scope where relevant. Error bars are not invented for deterministic calculations; parameter sensitivity is shown explicitly. The main manuscript and supplement use separate figure numbering, and all captions identify calculated rather than measured quantities.

Figure 2 was subsequently refined into a shaded ball-and-stick rendering with actual six-oxygen Al coordination polyhedra. Its orthographic 2x2x1 view, primitive-cell outline and periodic boundary neighbors are generated from the same CIF as the coordinate table. A display-only fractional z translation of +0.20 is disclosed in the caption. Four camera orientations were compared before selecting azimuth -35 degrees and elevation 16 degrees. The [offline interactive viewer](../visualizations/crystal_v11/LiMgAlO2B2_S2.html), its geometry record and renderer accompany the vector publication snapshot; see [rendering conventions](../visualizations/crystal_v11/README.md). No DFT values were changed by this visualization revision.

Figure 4 now shares its six band-resolved surfaces with a [WebGL viewer](../visualizations/fermi_v11/README.md). The original eigenvalue archives, isovalue, trilinear display sampling and clipped polygons are unchanged; all six polygon hashes and surface areas match the independently saved baseline. Vertex normals are averaged for shading without moving vertices. Equal Cartesian-axis scales preserve the true a/c ratio. The selected (-35,28)-degree orthographic view, categorical amber/blue/teal palette, 600 dpi surface images and vector labels improve presentation without adding electronic-structure resolution.

Outstanding scientific work includes joint k/q/smearing convergence, complete mixed-cell phonons, disorder-specific EPC/scattering, anisotropic Eliashberg theory, isotope mass derivatives, anharmonicity and a larger competing-phase pool. The revised manuscript is a review draft, not a claim that these open calculations have been completed.
