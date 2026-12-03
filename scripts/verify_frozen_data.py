#!/usr/bin/env python3
"""Self-contained integrity, privacy-sanitization, and manuscript-value verifier
for the frozen archival repository `strong-bond-metallization-limgalo2b2`.

Usage:
    python3 scripts/verify_frozen_data.py
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FORBIDDEN_STRINGS = ["/home/ubuntu/", "/Users/", "SCLibCompute", "jackzhou", "device_id"]
CJK_RE = re.compile(r"[\u3000-\u303f\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\uff00-\uffef]")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_checksums() -> None:
    sums_path = ROOT / "SHA256SUMS"
    if not sums_path.exists():
        raise FileNotFoundError("Missing SHA256SUMS manifest")
    checked = 0
    for line in sums_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        expected, rel = line.split("  ", 1)
        fp = ROOT / rel
        assert fp.exists(), f"Missing archived file listed in SHA256SUMS: {rel}"
        actual = sha256_file(fp)
        assert actual == expected, f"Checksum mismatch for {rel}: {actual} != {expected}"
        checked += 1
    print(f"[OK] SHA256SUMS verified for {checked} archived files.")


def verify_sanitization() -> None:
    leaks = []
    cjk_hits = []
    for fp in sorted(ROOT.rglob("*")):
        if fp.is_dir() or ".git" in fp.parts or "__pycache__" in fp.parts or fp.name == "verify_frozen_data.py":
            continue
        if fp.suffix.lower() in {".png", ".pdf", ".zip", ".npz", ".pyc"}:
            continue
        txt = fp.read_text(encoding="utf-8", errors="ignore")
        for bad in FORBIDDEN_STRINGS:
            if bad in txt:
                leaks.append((str(fp.relative_to(ROOT)), bad))
        if CJK_RE.search(txt):
            cjk_hits.append(str(fp.relative_to(ROOT)))
    assert not leaks, f"Private path/identifier leak detected: {leaks[:5]}"
    assert not cjk_hits, f"Non-English CJK text detected in public repo: {cjk_hits}"
    print("[OK] Privacy sanitization & English-only audit passed (0 leaks, 0 CJK chars).")


def verify_headline_numbers() -> None:
    reg = json.loads((ROOT / "data/candidate_register_t387_final.json").read_text())
    q332 = json.loads((ROOT / "data/pbe_3d_3x3x2_and_sigma_deformation.json").read_text())
    ps = json.loads((ROOT / "data/pbesol_oncvpsp_independent_verification.json").read_text())
    tg = json.loads((ROOT / "data/twogap_eliashberg_calibration.json").read_text())
    hull = json.loads((ROOT / "data/hull38_pressure_defects_epitaxy.json").read_text())
    zb = json.loads((ROOT / "data/zone_boundary_A_M_disorder_cdw.json").read_text())
    iso = json.loads((ROOT / "data/isotope_and_mode_decomposition_limgalo2b2.json").read_text())
    comp = json.loads((ROOT / "data/compute_ledger_summary.json").read_text())
    ga = json.loads((ROOT / "data/gamma_to_A_band_dispersion_verified.json").read_text())

    # Milestone counts
    assert reg["discovery_goal_met"] is True
    assert reg["accepted_counts_by_highest_tier"] == {"tier1": 2, "tier2": 1, "tier3": 1}

    # LiMgAlO2B2_S2 3D 3x3x2 & PBEsol cross-checks
    limg_3d = q332["dense_3d_q332"]["LiMgAlO2B2_S2"]
    assert limg_3d["matdyn_24x24x12"]["total_modes"] == 14007
    assert limg_3d["matdyn_24x24x12"]["count_lt_minus1"] == 0
    s015 = limg_3d["bz_elph"]["full_modes_by_sigma"]["0.015"]
    assert abs(s015["lambda_BZ"] - 0.8021) < 1e-4
    assert abs(s015["omega_log_K"] - 860.18) < 0.1
    assert abs(s015["Tc_AD_010_K"] - 42.31) < 0.05
    assert abs(s015["Tc_AD_013_K"] - 34.03) < 0.05

    ps_limg = ps["targets"]["LiMgAlO2B2_S2"]["bz_verification"]
    assert ps_limg["matdyn_24x24x8"]["count_lt_minus1"] == 0
    assert abs(ps_limg["bz_elph"]["full_modes_by_sigma"]["0.015"]["Tc_AD_010_K"] - 38.86) < 0.05

    # Two-gap calibrated interval
    tg_3d = tg["sensitivity_matrix"]["LiMgAlO2B2_S2_PBE_3D_q332"]["twogap_MgB2_calibrated"]["Tc_by_mu"]
    assert abs(tg_3d["0.15"] - 41.10) < 0.05
    assert abs(tg_3d["0.12"] - 49.78) < 0.05
    assert abs(tg_3d["0.10"] - 55.90) < 0.05

    # True Gamma -> A sigma doublet dispersion
    ga_limg = ga["LiMgAlO2B2_S2"]["gamma_to_A_points"]
    e_g = ga_limg[0]["eig_minus_Ef_eV"][12]
    e_a = ga_limg[-1]["eig_minus_Ef_eV"][12]
    assert abs(e_g - e_a) < 0.001, f"Unexpected Gamma-A sigma dispersion: {e_g} vs {e_a}"

    # Falsification checks (Li2 M/A soft modes & hull)
    assert zb["wave3a_highsym_A_M"]["high_sym_dfpt"]["Li2AlO2B2_S2_M_pbe"]["min_freq_cm1"] < -250.0
    assert zb["zone_boundary_A_check"]["checks"]["Li2AlO2B2_S2_pbesol"]["min_freq_cm1"] < -30.0
    assert zb["wave3b_M_pbesol_disorder_cdw"]["LiMgAlO2B2_S2_M_pbesol"]["min_freq_cm1"] > 185.0
    assert abs(hull["module1_complete_hull_0gpa"]["candidate_complete_hull_0gpa"]["LiMgAlO2B2_S2"]["complete_38phase_hull"]["E_hull_meV_per_atom"] - 134.13) < 0.05
    assert abs(iso["element_lambda_shares"]["B"] - 0.6732) < 1e-4
    assert abs(iso["predicted_partial_isotope_exponents_alpha"]["Li"] - 0.077) < 1e-3

    # Compute ledger
    assert comp["total_runs"] == 765
    assert comp["phase_comparison"]["Phase_I_Pre_v6_R001_R379"]["runs"] == 344
    assert comp["phase_comparison"]["Phase_II_v6_R380_T387"]["runs"] == 421

    print("[OK] Legacy v1.0 archival values verified; this does not validate superseded interpretations. See v1.1 audit.")


if __name__ == "__main__":
    verify_checksums()
    verify_sanitization()
    verify_headline_numbers()
    print("ALL VERIFICATION CHECKS PASSED.")
