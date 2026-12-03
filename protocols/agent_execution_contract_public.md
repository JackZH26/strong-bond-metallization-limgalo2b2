# Public Summary of Agent Execution & Anti-Fabrication Contract

This document summarizes the scientific governance and reproducibility rules enforced by the execution harness throughout the Al–O closed-loop study (sanitized for public archival release; host-specific machine paths and local service policies omitted).

## 1. Provenance and Anti-Fabrication Rules
- Every reported DFT/DFPT result must be backed by a real input file, raw standard output, code binary version and SHA-256 hash, convergence receipt, and pseudopotential manifest.
- Hypotheses, literature benchmarks, computed outputs, and unresolved claims must be logged in separate fields.
- Numerical timeouts, convergence errors, or I/O interruptions are never counted as physical rejections; they are recorded as unresolved attempts with explicit reopen conditions.

## 2. Independent Originality Admission (Gate 0)
- Before promoting any candidate, freeze its stoichiometry, Wyckoff occupancy/stacking, mechanistic claim, and strongest competing explanations.
- Query multiple structural databases (Alexandria-PBE, Materials Project, Materials Cloud MC3D, JARVIS-DFT, NOMAD) alongside explicit positive controls (`MgB2`, `La3Ni2O7`, `Al4O4C`) to verify API health.
- If an identical prototype/composition precedent is discovered, withdraw the originality claim immediately and archive the structure in the reference library (e.g., `Ti4Al2NO`).

## 3. Progressive Physical Verification (Tier-1 to Tier-3)
- **Tier-1**: Material-specific stationary structure (variable-cell relaxation followed by independent fixed-basis cold SCF rebuild: max force <= 0.02057 eV/A, principal stress <= 0.05 GPa), strict acoustic-sum-rule (`dynmat.x`, `asr='crystal'`) Gamma-point phonon stability, and spin-polarized (`nspin=2`) nonmagnetic/metallic verification.
- **Tier-2**: Same-structure pairing mechanism and Brillouin-zone electron–phonon scale calibrated against same-protocol positive/negative anchors (`MgB2`, `AlB2`), plus matched isostructural causal control (`Al -> Ga`) for Route B.
- **Tier-3**: Cross-functional and cross-pseudopotential independent replication (`PBE-SSSP` vs `PBEsol-ONCVPSP`), direct 3D zone-boundary DFPT checks (`Gamma`, `A`, `M`, `K`, `H`), expanded competing-phase hull and pressure comparison, vacancy/antisite/disorder audit, and a falsifiable experimental protocol distinguishing intrinsic bulk superconductivity from impurity artifacts.

## 4. Desktop Execution Discipline (Strategy v6 / `engine_v6`)
- Single heavy Quantum ESPRESSO job at a time (`4 MPI ranks, -nk 4, OMP_NUM_THREADS=1, nice 10`) on an Apple M4 Pro Mac mini (14 CPU cores, 48 GiB unified memory).
- Real-time CPU idle, free+inactive memory, and disk-space admission guards.
- Three-tier storage lifecycle (`L0` permanent text/XML/JSON/SHA-256 receipts; `L1` <= 25 GiB active wavefunctions; `L2` closed scratch wavefunctions hashed to manifest prior to deletion).
- Prohibition of per-round wrapper script cloning; Stage-in-One execution combining static audit, native calculation, endpoint verification, and ledger update within one bounded round.
