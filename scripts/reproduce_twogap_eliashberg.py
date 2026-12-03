#!/usr/bin/env python3
"""LEGACY v1.0 reproduction only. The clipped matrix can violate the fixed-coupling
sum rule. Use reproduce_pairing_v11.py for constrained sensitivity analyses.
This archived approximation is not an Eliashberg equation solver.

Zero-dependency reproduction of the Allen-Dynes strong-coupling Tc and
MgB2-calibrated 2x2 Suhl-Matthias-Walker / linearized two-gap Eliashberg
sensitivity matrix directly from frozen JSON data.

Usage:
    python3 scripts/reproduce_twogap_eliashberg.py
"""
from __future__ import annotations

import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def allen_dynes_strong(lam: float, wlog_K: float, mu_star: float, w2_ratio: float = 1.15) -> float:
    if lam <= mu_star or wlog_K <= 0.0:
        return 0.0
    lam1 = 2.46 * (1.0 + 3.8 * mu_star)
    lam2 = 1.82 * (1.0 + 6.3 * mu_star) * w2_ratio
    f1 = (1.0 + (lam / lam1) ** 1.5) ** (1.0 / 3.0)
    f2 = 1.0 + ((w2_ratio - 1.0) * lam * lam) / (lam * lam + lam2 * lam2)
    denom = lam - mu_star * (1.0 + 0.62 * lam)
    if denom <= 0.0:
        return 0.0
    return (f1 * f2 * wlog_K / 1.2) * math.exp(-1.04 * (1.0 + lam) / denom)


def max_eig_2x2(a: float, b: float, c: float, d: float) -> float:
    tr = a + d
    det = a * d - b * c
    disc = max(0.0, tr * tr - 4.0 * det)
    return 0.5 * (tr + math.sqrt(disc))


def solve_twoband(lam_iso: float, f_sig: float, r_aniso: float, interband_frac: float = 0.22) -> dict:
    f_pi = 1.0 - f_sig
    lam_pi = lam_iso / (f_sig * r_aniso + f_pi)
    lam_sig = r_aniso * lam_pi
    lam_sp = interband_frac * lam_sig
    lam_ss = lam_sig - lam_sp
    lam_ps = (f_sig / f_pi) * lam_sp if f_pi > 1e-6 else 0.0
    lam_pp = max(0.05, lam_pi - lam_ps)
    lam_eff = max_eig_2x2(lam_ss, lam_sp, lam_ps, lam_pp)
    return {
        "lam_ss": round(lam_ss, 4),
        "lam_sp": round(lam_sp, 4),
        "lam_ps": round(lam_ps, 4),
        "lam_pp": round(lam_pp, 4),
        "lambda_eff_twogap": round(lam_eff, 4),
    }


def calibrate_r(lam_mgb2: float, wlog_mgb2: float, f_sig_lit: float = 0.43, mu_cal: float = 0.12) -> float:
    best_r, best_err = 2.5, 1e9
    for i in range(651):
        r = 1.5 + i * 0.01
        tb = solve_twoband(lam_mgb2, f_sig_lit, r)
        tc = allen_dynes_strong(tb["lambda_eff_twogap"], wlog_mgb2, mu_cal)
        err = abs(tc - 39.0)
        if err < best_err:
            best_err = err
            best_r = r
    return round(best_r, 3)


def main() -> None:
    frozen = json.loads((ROOT / "data/twogap_eliashberg_calibration.json").read_text(encoding="utf-8"))
    pbe_bz = json.loads((ROOT / "data/pbe_3x3x1_bz_tc_final.json").read_text(encoding="utf-8"))["targets"]
    ps_bz = json.loads((ROOT / "data/pbesol_oncvpsp_independent_verification.json").read_text(encoding="utf-8"))["targets"]
    q332 = json.loads((ROOT / "data/pbe_3d_3x3x2_and_sigma_deformation.json").read_text(encoding="utf-8"))["dense_3d_q332"]["LiMgAlO2B2_S2"]["bz_elph"]["full_modes_by_sigma"]["0.015"]

    r_pbe = calibrate_r(
        pbe_bz["ref_MgB2"]["allen_dynes_full_modes_by_sigma_Ry"]["0.015"]["lambda_BZ"],
        pbe_bz["ref_MgB2"]["allen_dynes_full_modes_by_sigma_Ry"]["0.015"]["omega_log_K"],
    )
    r_ps = calibrate_r(
        ps_bz["ref_MgB2"]["bz_verification"]["bz_elph"]["full_modes_by_sigma"]["0.015"]["lambda_BZ"],
        ps_bz["ref_MgB2"]["bz_verification"]["bz_elph"]["full_modes_by_sigma"]["0.015"]["omega_log_K"],
    )
    print(f"Calibrated MgB2 anisotropy ratio (Tc=39.0 K @ mu*=0.12): PBE r={r_pbe:.2f}, PBEsol r={r_ps:.2f}")
    assert abs(r_pbe - frozen["mgb2_anisotropy_calibration_r"]["PBE_SSSP"]) < 0.02
    assert abs(r_ps - frozen["mgb2_anisotropy_calibration_r"]["PBEsol_ONCVPSP"]) < 0.02

    checks = [
        ("ref_MgB2_PBE_q442", pbe_bz["ref_MgB2"]["allen_dynes_full_modes_by_sigma_Ry"]["0.015"]["lambda_BZ"],
         pbe_bz["ref_MgB2"]["allen_dynes_full_modes_by_sigma_Ry"]["0.015"]["omega_log_K"], 0.43, r_pbe),
        ("ref_MgB2_PBEsol_q442", ps_bz["ref_MgB2"]["bz_verification"]["bz_elph"]["full_modes_by_sigma"]["0.015"]["lambda_BZ"],
         ps_bz["ref_MgB2"]["bz_verification"]["bz_elph"]["full_modes_by_sigma"]["0.015"]["omega_log_K"], 0.43, r_ps),
        ("LiMgAlO2B2_S2_PBE_q331", pbe_bz["LiMgAlO2B2_S2"]["allen_dynes_full_modes_by_sigma_Ry"]["0.015"]["lambda_BZ"],
         pbe_bz["LiMgAlO2B2_S2"]["allen_dynes_full_modes_by_sigma_Ry"]["0.015"]["omega_log_K"], 0.8389, r_pbe),
        ("LiMgAlO2B2_S2_PBEsol_q331", ps_bz["LiMgAlO2B2_S2"]["bz_verification"]["bz_elph"]["full_modes_by_sigma"]["0.015"]["lambda_BZ"],
         ps_bz["LiMgAlO2B2_S2"]["bz_verification"]["bz_elph"]["full_modes_by_sigma"]["0.015"]["omega_log_K"], 0.8326, r_ps),
        ("LiMgAlO2B2_S2_PBE_3D_q332", q332["lambda_BZ"], q332["omega_log_K"], 0.8389, r_pbe),
    ]

    print(f"\n{'Pipeline':28s} {'lam_iso':>7s} {'wlog(K)':>8s} {'Iso(0.10/0.13)':>15s} {'2Gap(0.10/0.12/0.15)':>22s}")
    for key, lam, wlog, fsig, r_cal in checks:
        iso10 = allen_dynes_strong(lam, wlog, 0.10)
        iso13 = allen_dynes_strong(lam, wlog, 0.13)
        tb = solve_twoband(lam, fsig, r_cal)
        t10 = allen_dynes_strong(tb["lambda_eff_twogap"], wlog, 0.10)
        t12 = allen_dynes_strong(tb["lambda_eff_twogap"], wlog, 0.12)
        t15 = allen_dynes_strong(tb["lambda_eff_twogap"], wlog, 0.15)
        ref = frozen["sensitivity_matrix"][key]["twogap_MgB2_calibrated"]["Tc_by_mu"]
        assert abs(t12 - ref["0.12"]) < 0.05, f"Mismatch for {key}: {t12} vs {ref['0.12']}"
        print(f"{key:28s} {lam:7.4f} {wlog:8.2f} {iso10:6.2f} / {iso13:5.2f} K  {t10:5.2f} / {t12:5.2f} / {t15:5.2f} K")

    print("\nPASS: Two-gap Eliashberg calibration reproduced within < 0.05 K of frozen dataset.")


if __name__ == "__main__":
    main()
