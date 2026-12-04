> **Archival Notice (Historical v1.0 Snapshot):** This Markdown file preserves the v1.0 Supplementary Information archived at Zenodo (`10.5281/zenodo.24770794`). It is superseded by the current **v1.1 revised Supplementary Information** (`manuscript/supplementary_v11_scientific_reports.pdf` and `manuscript/latex/supplementary_v11.tex`).

# Supplementary Information

**Title:** From Strong-Bond Metallization to $\mathrm{LiMgAlO_2B_2}$: Mechanistic Large Language Model and Lightweight DFT Co-Design of Polar Aluminum-Oxyboride Superconductor Candidates  
**Target Journal:** *Scientific Reports* (v1.0 Frozen Snapshot, 2026-12-03; Zenodo DOI: https://doi.org/10.5281/zenodo.24770794)  
**Author:** Jian Zhou, Principal Investigator, JZ Institute of Science (https://jzis.org/; jack@jzis.org)

---

## Supplementary Note S1 | Scientific Goal Contract (`GOAL.md` v5) and Prospective Blind Ablation Protocol (H3)

The entire closed-loop study operated under a user-confirmed scientific contract (`protocols/GOAL_v5_scientific_contract.md`), which remained unchanged throughout both operational phases (`R001–R379` and `R380–T387`). Key binding clauses enforced on every iteration were:

1. **Dual-route scope**: Route A tests whether the Al–O network directly carries low-energy electrons and participates in pairing; Route B requires matched causal controls (e.g., isostructural $\mathrm{Al\to Ga}$ substitution) proving a quantitative causal impact of the Al-containing structural unit on the active electronic layer. Placing a known superconductor on an inert aluminum-containing substrate does not qualify.
2. **Originality as an independent gate**: Stoichiometry, atomic occupancy/stacking, physical mechanism, and strongest competing explanations are frozen prior to tier promotion and queried against Alexandria-PBE, Materials Project, Materials Cloud MC3D (COD/MPDS/ICSD experimental-curated), JARVIS-DFT, and NOMAD with live positive controls (`MgB2`, `La3Ni2O7`). Identical precedents trigger immediate originality withdrawal into the reference library (as executed for `Ti4Al2NO`).
3. **Three-tier physical acceptance**: Tier-1 requires material-specific stationary structure (independent fixed-basis cold SCF rebuild: max force $\le 0.02057\text{ eV \AA}^{-1}$, principal stress $\le 0.05\text{ GPa}$), strict crystal-ASR $\Gamma$ phonon stability, and spin-polarized verification; Tier-2 adds same-structure pairing scale and matched causal controls; Tier-3 requires independent cross-functional/cross-pseudopotential replication, competing-phase/compensation/disorder falsification, and a falsifiable experimental protocol separating intrinsic superconductivity from impurity artifacts.
4. **Prospective H3 blind ablation protocol (future work)**: Because Phase I and Phase II co-varied in LLM model and harness architecture, rigorous evaluation of hypothesis H3 (whether mechanism-constrained LLM proposals outperform rule-based or unconstrained generators at fixed budget) is deferred to a frozen prospective benchmark: identical Al–O chemical scope, max-atom cap, DFT backend, and acceptance verifier across Arm A (rule-based Wyckoff substitution), Arm B (LLM with host constraints only), and Arm C (same LLM with strong-bond mechanism design cards, `protocols/mechanism_design_card_template.json`), evaluated on unseen composition/prototype holdouts using independent candidates passing Tier-1/Tier-2 per 1,000 CPU core-hours as the primary endpoint.

---

## Supplementary Note S2 | Desktop Agent Harness Architecture (`Codex` $\to$ `Cindy` + `engine_v6`)

All 765 archived DFT/DFPT runs executed on a single consumer desktop workstation (**Apple Mac mini, M4 Pro, 14 CPU cores [10 performance + 4 efficiency], 48 GiB unified memory, macOS**) running Quantum ESPRESSO v7.5 (`arm64` build) shared with an existing background project (`SCWiki`, strictly prioritized).

- **Early Harness (`Strategy v1–v5`, `R001–R379`)**: Single-core (`1 MPI`, `nice 19`) execution with conservative `4 GiB` cap, frequent symmetry disabling (`nosym=.true.`), repeated `nspin=2` relaxations on verified nonmagnetic states, hard `nstep=10` BFGS truncation, per-round wrapper script cloning, and uncleaned binary `scratch` directories reaching `157.07 GiB` (99% disk utilization).
- **Refactored Harness (`Strategy v6 / engine_v6`, `R380–T387`, `protocols/strategy_v6_governance.json`)**:
  1. **Parallel k-pool execution**: `mpirun -np 4 pw.x/ph.x -nk 4`, `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `nice 10`, reserving 6 performance + 4 efficiency cores for macOS and `SCWiki`.
  2. **Live admission and runtime guards**: Single concurrent QE job, `SCWiki` CPU $\le 10\%$, two-sample CPU idle $\ge 45\%$, free+inactive memory $\ge 14\text{ GiB}$ (runtime floor `8 GiB`), disk free $\ge 30\text{ GiB}$.
  3. **Three-tier storage lifecycle**: `L0` permanent text/XML/JSON/SHA-256 receipts; `L1` active endpoint wavefunctions $\le 25\text{ GiB}$; `L2` closed-round scratch binaries hashed to manifest before unlinking (reclaimed $>155\text{ GiB}$; final free disk `145 GiB`).
  4. **Stage-in-One governance**: Prohibited per-round wrapper cloning; combined static check, native QE execution, endpoint verification, phase-competition accounting, and ledger update in single closed cycles.

---

## Supplementary Note S3 | LLM Model Evolution (`GPT-Astra6` $\to$ `Gemini 4 Carbon / Gemini 4 Neon`) and 765-Run Audit

Every run directory in the private research archive contains a `run_metadata.json` receipt recording wall time, MPI ranks, executable/input/stdout SHA-256 hashes, and peak memory. The sanitized public table `data/compute_ledger_765_runs.csv` and summary `data/compute_ledger_summary.json` aggregate all **765 verified runs** (`132.61 wall-hours`, `252.45 estimated core-hours`).

### Supplementary Table S1. Stage-by-stage compute and milestone breakdown (765 verified QE runs)

| Phase / Stage | Calendar Window | Model & Harness Stack* | Runs (`pw.x` / `ph.x`) | Wall Time (h) | Core-Hours | Key Scientific Outcome |
| :--- | :---: | :--- | :---: | :---: | :---: | :--- |
| **Phase I (`R001–R379`)** | Nov 15–29 (14 d) | `GPT-Astra6` + early Codex (`v1–v5`) | `344` (`344` / `0`) | `92.65` | `92.65` | SHA-256 provenance, 32 hypotheses, `Al8O8CN` pre-stationary; 71.3% churn in `R300–R379`; `0/0/0` tiers |
| **Phase II-a (`R380–R382`)** | Nov 30–Dec 1 | `Gemini 4 Carbon / Neon` + Cindy (`engine_v6`) | `55` (`54` / `1`) | `4.43` | `17.73` | Strategy v6 refactor; `Al8O8CN` **Tier-1** + 108-mode $\Gamma$ phonon + EPC falsification ($D_{\text{FS}} \le 0.69\text{ eV \AA}^{-1}$) |
| **Phase II-b (`R383–R385`)** | Dec 1–2 | `Gemini 4 Carbon / Neon` + Cindy (`engine_v6`) | `53` (`53` / `0`) | `5.71` | `22.84` | 20 heterojunctions (`H07`/`H09`) work-function falsification; bulk oxyboride leads recovered from `R383` |
| **Phase II-c (`Plan 63`)** | Dec 2 | `Gemini 4 Carbon / Neon` + Cindy (`engine_v6`) | `58` (`44` / `14`) | `6.53` | `26.12` | Panoramic adjudication of Tracks 1–5 (`Al8O8CB`, `SrAlOB6C6`, `La2SrAlNi2O7F2`, `Ti4Al2NO`, `O1` borides) |
| **Phase II-d (`T386`)** | Dec 2 | `Gemini 4 Carbon / Neon` + Cindy (`engine_v6`) | `81` (`65` / `16`) | `12.85` | `51.38` | `dynmat.x` ASR shear saddle $\to$ downhill **`P3m1-S2`** discovery; `Tier-2: 0 -> 2`; Track 3 closure |
| **Phase II-e (`T387`)** | Dec 2–3 | `Gemini 4 Carbon / Neon` + Cindy (`engine_v6`) | `174` (`163` / `11`) | `10.44` | `41.72` | PBEsol-ONCVPSP, 3D `3×3×2`, `A/M` DFPT (`Li2` intercepted), 38-phase hull, defects, 5D veto $\to$ **`LiMgAlO2B2-S2` Tier-3** |
| **Grand Total** | **18 days** | — | **`765` (`723` / `42`)** | **`132.61`** | **`252.45`** | **`Tier-3 = 1, Tier-2 = 1, Tier-1 = 2`** |

*\*Provenance disclosure: Run-level QE metadata (`engine_version`, timestamps, hashes) is directly archived in `data/compute_ledger_765_runs.csv`. Exact per-session LLM model identifiers (`GPT-Astra6`, `Gemini 4 Carbon`, `Gemini 4 Neon`) reflect the project PI's harness session logs and are not embedded inside Quantum ESPRESSO stdout files; model names correspond to the versions active in the PI's research environment during November–December 2026 and should be mapped to public release identifiers upon journal submission if vendor naming changes. Because LLM switching co-varied with Strategy v6 refactoring and Phase-I foundation building, no controlled superiority claim between commercial models is made.*

---

## Supplementary Note S4 | Extended Tables for Six-Track Screening, 38-Phase Hull, Smearing Scans, and Spectroscopic Fingerprints

### Supplementary Table S2. Complete 0 GPa competing-phase decomposition and 0–30 GPa enthalpy audit (`data/hull38_pressure_defects_epitaxy.json`)

| Candidate | Pool / Pressure | Vol/atom ($\mathrm{\AA^3}$) | $E_{\text{hull}}$ or $H_{\text{hull}}$ ($\text{meV atom}^{-1}$) | Balanced Competing Decomposition Facet |
| :--- | :---: | :---: | :---: | :--- |
| `LiMgAlO2B2_S2` | 22-phase, 0 GPa | `9.403` | `+111.38` | Legacy 22-phase reference pool |
| **`LiMgAlO2B2_S2`** | **38-phase, 0 GPa** | **`9.401`** | **`+134.13`** (`+131.06` M2 grid) | $0.343\,\gamma\text{-LiAlO}_2 + 0.229\,\mathrm{MgO} + 0.229\,\mathrm{LiB_3} + 0.143\,\mathrm{MgB_4} + 0.057\,\mathrm{Al}$ |
| `LiMgAlO2B2_S2` | 10 / 20 / 30 GPa | `8.786 / 8.331 / 7.966` | `+142.81 / +173.15 / +200.24` | $0.571\,\alpha\text{-LiAlO}_2 + 0.429\,\mathrm{MgB_2}$ |
| `Li2AlO2B2_S2` | 22-phase $\to$ 38-phase, 0 GPa | `9.087` | `+118.59 -> +177.83` | $0.476\,\gamma\text{-LiAlO}_2 + 0.381\,\mathrm{LiB_3} + 0.119\,\mathrm{Li_5AlO_4} + 0.024\,\mathrm{LiAl}$ |
| `Li2AlO2B2_S2` | 10 / 20 / 30 GPa | `8.405 / 7.912 / 7.527` | `+181.12 / +206.23 / +235.57` | $\alpha\text{-LiAlO}_2 + \mathrm{LiB_3/AlB_2} + \mathrm{Li_2O} + \mathrm{LiAl/\alpha\text{-}B_{12}}$ |
| `NaMgAlO2B2_S2` | 22-phase $\to$ 38-phase, 0 GPa | `10.576` | `+161.34 -> +161.34` | $0.571\,\mathrm{NaAlO_2} + 0.429\,\mathrm{MgB_2}$ |

*Note: Of 16 newly queried quaternary/quinary competitors in Module 1, 15 converged cleanly (`completed_accepted`) and 1 (`Li3BO3_P21c`, 28 atoms) reached the 902 s wall limit (`attempt_incomplete_or_failed`) and is excluded from the final LP hull.*

### Supplementary Table S3. Full Gaussian broadening scan of isotropic Allen–Dynes $T_c$ ($\mu^* = 0.10$, K)

| Pipeline | $\sigma = 0.005^*$ | $0.010$ | **$0.015$ (Anchor)** | $0.020$ | $0.025$ | $0.030\text{ Ry}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `ref_MgB2` (`PBE 4×4×2`) | `54.04` | `28.13` | **`23.90`** | `20.48` | `17.56` | `15.21` |
| `ref_MgB2` (`PBEsol-ONCV 4×4×2`) | `46.82` | `22.59` | **`18.29`** | `15.26` | `12.93` | `11.13` |
| `LiMgAlO2B2_S2` (`PBE 3×3×1`) | `165.65` | `69.64` | **`38.27`** | `24.45` | `14.98` | `8.84` |
| `LiMgAlO2B2_S2` (`PBEsol-ONCV 3×3×1`) | `159.72` | `79.74` | **`38.86`** | `22.21` | `13.35` | `8.06` |
| **`LiMgAlO2B2_S2` (`PBE 3D 3×3×2`)** | `167.37` | `71.02` | **`42.31`** | `28.50` | `18.18` | `11.22` |
| `Li2AlO2B2_S2` (`PBE 3×3×1`, diag.) | `208.16` | `96.65` | `62.10` | `50.88` | `47.15` | `45.64` |
| `Li2AlO2B2_S2` (`PBEsol 3×3×1`, diag.) | `162.75` | `73.18` | `57.73` | `50.08` | `46.39` | `44.62` |

*\*Values at $\sigma = 0.005\text{ Ry}$ are documented explicitly as finite-$k$-mesh double-delta undersampling artifacts (visibly affecting `ref_MgB2` as well) and are not used as physical $T_c$ predictions.*

### Supplementary Table S4. Complete direct DFPT high-symmetry phonon frequencies of `LiMgAlO2B2_S2` vs `Li2AlO2B2_S2` ($\text{cm}^{-1}$)

| High-Symmetry $q$-Point | `LiMgAlO2B2_S2` (PBE-SSSP) | `LiMgAlO2B2_S2` (PBEsol-ONCV) | `Li2AlO2B2_S2` (PBE-SSSP) | `Li2AlO2B2_S2` (PBEsol-ONCV) |
| :--- | :---: | :---: | :---: | :---: |
| $\Gamma = (0,0,0)$ (`asr='crystal'`) | `+113.66 / +115.11` | `+94.79` | `+103.36 / +101.75` | `+67.26` |
| $q_2 = (\tfrac{1}{3}, 0, 0)$ | `+157.04 / +156.95` | `+165.01` | `+132.80` | `+106.03` |
| $K = (\tfrac{1}{3}, \tfrac{1}{3}, 0)$ | `+236.34 / +236.36` | `+251.31` | `+275.48` | `+284.00` |
| $M = (\tfrac{1}{2}, 0, 0)$ | **`+180.74`** | **`+190.42`** | **`-257.80` (B$_2$ buckling)** | *Not run (already falsified)* |
| $A = (0, 0, \tfrac{1}{2})$ | **`+62.58 / +62.97`** | **`+47.97`** | `+81.76` | **`-31.32` (interlayer shear)** |
| $q_4 = (\tfrac{1}{3}, 0, \tfrac{1}{2})$ (3D) | **`+156.21`** | — | — | — |
| $H = (\tfrac{1}{3}, \tfrac{1}{3}, \tfrac{1}{2})$ (3D) | **`+235.09`** | — | — | — |

### Supplementary Table S5. Spectroscopic and diffraction anti-$\mathrm{MgB_2}$ fingerprints of `LiMgAlO2B2_S2`

| Probe | Diagnostic Signature of `LiMgAlO2B2_S2` | Pure `MgB2` Impurity Behavior | Archival Source |
| :--- | :--- | :--- | :--- |
| **XRD (Cu $K\alpha$)** | `(001)` at `10.36°` ($I=100, d=8.541\text{ \AA}$); `(002)` `20.80°`; `(10-12)` `40.82°` | Zero peaks $<18^\circ$ (lowest `25.2°`, strongest `42.58°`) | `data/xrd_fingerprints_limgalo2b2_li2alo2b2.json` |
| **Raman / IR ($C_{3v}$)** | Softened $E$ (`489.8 cm⁻¹`, `99.2% B`), $A_1$ (`741.3 cm⁻¹`, `99.8% B`), $[\mathrm{AlO_2}]^-$ (`212.0, 484.5, 638.4 cm⁻¹`) | Single $E_{2g}$ peak (`~620 cm⁻¹`); `741 cm⁻¹` $A_1$ strictly forbidden | `data/raman_ir_fingerprints_limgalo2b2.json` |
| **Partial Isotope Shifts** | $\alpha_{\mathrm{B}}=0.256$, $\alpha_{\mathrm{Li}}=0.077$ (`+0.5–0.7 K` for $^{7}\mathrm{Li}\to{}^{6}\mathrm{Li}$), $\alpha_{\mathrm{O}}=0.027$ | $\alpha_{\mathrm{Li}} \equiv 0$, $\alpha_{\mathrm{O}} \equiv 0$ ($\Delta T_c \equiv 0$) | `data/isotope_and_mode_decomposition_limgalo2b2.json` |
