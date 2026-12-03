# Data Dictionary (`strong-bond-metallization-limgalo2b2`)

This document describes every frozen dataset, structure file, protocol artifact, and figure archived in this repository (snapshot frozen `2026-12-03T04:55Z`).

## 1. Crystal Structures (`structures/`)
- `LiMgAlO2B2_S2_P3m1_PBE_SSSP.cif` — Converged zero-pressure `P3m1 (#156)` 7-atom unit cell (`PBE-SSSP`, `60/480 Ry`, `a = 2.9831 Å, c = 8.5408 Å`).
- `LiMgAlO2B2_S2_P3m1_PBEsol_ONCVPSP.cif` — Independently converged cell (`PBEsol + PseudoDojo v0.4 ONCVPSP`, `84/336 Ry`, `a = 2.9666 Å, c = 8.4709 Å`).
- `Li2AlO2B2_S2_P3m1_PBE_SSSP.cif` & `Li2AlO2B2_S2_P3m1_PBEsol_ONCVPSP.cif` — Mg-free polar oxyboride `P3m1-S2` cells (Tier-2; intercepted at Tier-3 by direct `M`- and `A`-point DFPT soft modes).
- `NaMgAlO2B2_S2_P3m1_PBE_SSSP.cif` — Na-substituted `P3m1-S2` cell (Tier-1).
- `Al8O8CN_Pmc21_PBE_SSSP.cif` — Route-A donor-doped aluminum oxycarbonitride (`Pmc2_1 #26`, 36 atoms, Tier-1; closed at Tier-2 due to weak diffuse `Al 3s/3p` EPC).
- `La2SrAlNi2O7F2_P4mmm_PBE_U4.cif` — Track 3 ambient-pressure bilayer nickelate control (`P4/mmm #123`, 15 atoms, DFT+$U=4\text{ eV}$).

## 2. Primary Frozen Datasets (`data/`)
- `candidate_register_t387_final.json` — Final `GOAL.md` v5 candidate tier register (`tier3=1, tier2=1, tier1=2, discovery_goal_met=true`).
- `prior_art_five_database_audit.json` — Live API queries against Alexandria-PBE, Materials Project, Materials Cloud MC3D, JARVIS-DFT, and NOMAD with positive controls (`MgB2`, `La3Ni2O7`).
- `p3m1_s2_gamma_and_al_ga_controls.json` — Stationary properties, Gamma-point DFPT (`asr='crystal'`), `nspin=2` nonmagnetic verification, and isostructural `Al -> Ga` controls for all three S2 polymorphs.
- `pbe_3x3x1_bz_tc_final.json` — Exact star-multiplicity-weighted PBE-SSSP `3×3×1` (`LiMg/Li2`) and `4×4×2` (`ref_MgB2`) full-BZ Allen–Dynes sensitivity across $\sigma = 0.005\text{–}0.030\text{ Ry}$.
- `pbesol_oncvpsp_independent_verification.json` — Independent norm-conserving `PBEsol + ONCVPSP (84/336 Ry)` replication for `ref_MgB2`, `LiMgAlO2B2_S2`, `Li2AlO2B2_S2`, and Ga controls.
- `pbe_3d_3x3x2_and_sigma_deformation.json` — Full 3D `3×3×2` (`18×18×8` dense $k$, `24×24×12` matdyn = 14,007 modes, 0 imaginary) DFPT+EPC for `LiMgAlO2B2_S2` plus frozen-$E_{2g}$ $\sigma$-band deformation potentials $D_\sigma$.
- `gamma_to_A_band_dispersion_verified.json` — Verified $\Gamma \to A$ (`kx=ky=0`) eigenvalues extracted directly from QE XMLs confirming $\Delta E_{k_z} = 0.0003\text{ eV}$ for the `LiMgAlO2B2_S2` $\sigma$ doublet.
- `twogap_eliashberg_calibration.json` — Dense-mesh band-resolved Fermi-surface DOS ($f_\sigma = 83.9\% / 83.3\%$) and `MgB2`-calibrated $2\times 2$ two-gap Eliashberg sensitivity matrix ($\mu^* = 0.10\text{–}0.16$).
- `hull38_pressure_defects_epitaxy.json` — Complete 0 GPa competing-phase hull (15/16 new phases converged; `Li3BO3_P21c` wall-time timeout documented), 0–30 GPa high-pressure enthalpy, `q2` anharmonic single-well test, `2×2×1` $V_{\text{O}}/V_{\text{Li}}$ vacancies, stripe-AFM, and biaxial epitaxial strain (`-4%` to `+4%`).
- `zone_boundary_A_M_disorder_cdw.json` — Direct DFPT at $A=(0,0,\tfrac{1}{2})$ and $M=(\tfrac{1}{2},0,0)$ in PBE and PBEsol, PBEsol `Al -> Ga` DOS control (`+94.62%`), `2×1×1` 50/50 `Li/Mg` mixed-layer relaxation, and `Li2AlO2B2_S2` `2×1×1` $M$-point buckling relaxation (`-0.667 meV/atom`).
- `xrd_fingerprints_limgalo2b2_li2alo2b2.json` — Simulated Cu $K\alpha$ (`1.5406 Å`) XRD peak lists for S2 polymorphs and all competing phases (`MgB2`, $\alpha/\gamma$-`LiAlO2`, `LiB`, `LiB3`, `AlB2`).
- `raman_ir_fingerprints_limgalo2b2.json` — Symmetry-assigned `C3v` optical Raman/IR modes (`489.8 cm⁻¹` softened $E$, `741.3 cm⁻¹` `MgB2`-forbidden $A_1$, and polar `[AlO2]-` modes).
- `isotope_and_mode_decomposition_limgalo2b2.json` — 3D `3×3×2` element-resolved $\lambda$ weights (`B 67.3%, Li 20.1%, O 7.0%, Mg 3.9%, Al 1.7%`) and partial isotope exponents $\alpha_i$.
- `plan63_six_tracks_summary.json`, `al8o8cn_tier1_and_epc_falsification.json`, `track3_la2sralni2o7f2_closure.json` — Frozen evidence for the six-track panoramic exploration and Route-A falsifications.
- `pseudopotential_manifests.json` — Full SHA-256 hashes for both PBE-SSSP and PBEsol-ONCVPSP pseudopotential suites.
- `compute_ledger_765_runs.csv` & `compute_ledger_summary.json` — Sanitized run-by-run execution ledger (765 Quantum ESPRESSO runs, 132.61 wall-hours, 252.45 estimated core-hours on one Apple M4 Pro Mac mini).

## 3. Protocols (`protocols/`) & Scripts (`scripts/`)
- `GOAL_v5_scientific_contract.md`, `strategy_v6_governance.json`, `agent_execution_contract_public.md`, `mechanism_design_card_template.json` — Complete transferable prompt and governance stack.
- `verify_frozen_data.py`, `reproduce_twogap_eliashberg.py`, `reproduce_s2_seed_generator.py`, `generate_figures.py`, and `qe_reference_inputs/` — Zero-dependency verification, figure generation, and QE reference templates.
