#!/usr/bin/env python3
"""Reproduce the eigenvector-matched Gamma/A Kohn-anomaly audit, 2kF phase-space
breakdown, polar C3v band-12 avoided-crossing metrics, mass-weighted versus
displacement-weighted modal participation, and 2x2x1 defect supercell provenance.
"""
from pathlib import Path
import json
import math
import re
import numpy as np
from reproduce_pairing_v11 import ad

ROOT = Path(__file__).resolve().parents[1]
ATOM_MASSES_AMU = {
    "Al": 26.981538,
    "B": 10.811000,
    "Li": 6.941000,
    "Mg": 24.305000,
    "O": 15.999000,
}


def parse_dyn(dyn_path: Path, asr_path: Path):
    txt = dyn_path.read_text()
    lines = txt.splitlines()
    hdr = lines[2].split()
    ntyp, nat = int(hdr[0]), int(hdr[1])
    species = {}
    for line in lines[7 : 7 + ntyp]:
        m = re.search(r"(\d+)\s+'([^']+)'\s+([\d.Ee+-]+)", line)
        species[int(m.group(1))] = m.group(2).strip()
    els = [species[int(l.split()[1])] for l in lines[7 + ntyp : 7 + ntyp + nat]]
    masses = np.array([ATOM_MASSES_AMU[el] for el in els], dtype=float)
    blocks = re.split(
        r"freq\s*\(\s*\d+\)\s*=",
        txt.split("Diagonalizing the dynamical matrix")[-1],
    )[1:]
    freqs = [
        float(re.search(r"=\s*([-\d.]+)\s*\[cm-1\]", b).group(1)) for b in blocks
    ]
    f_asr = [
        float(x)
        for x in re.findall(r"=\s*([-\d.]+)\s*\[cm-1\]", asr_path.read_text())
    ]
    assert len(f_asr) == len(freqs)
    freqs = np.array(f_asr, dtype=float)
    vecs_e = []
    for b in blocks:
        v = np.array(
            re.findall(
                r"\(\s*([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s*\)",
                b,
            ),
            dtype=float,
        )
        u = v[:, 0::2] + 1j * v[:, 1::2]
        e = u * np.sqrt(masses)[:, None]
        e /= np.linalg.norm(e)
        vecs_e.append(e.reshape(-1))
    return els, masses, freqs, np.array(vecs_e)


def main():
    els12, masses, f12, e12 = parse_dyn(
        ROOT / "data/gamma_raw_v11/LiMgAlO2B2_S2.dynG",
        ROOT / "data/gamma_raw_v11/LiMgAlO2B2_S2.asr_crystal.out",
    )
    els9, _, f9, e9 = parse_dyn(
        ROOT / "data/raw_v11/limg_pbe_q332/LiMgAlO2B2_S2.dyn1",
        ROOT / "data/raw_v11/limg_pbe_q332/LiMgAlO2B2_S2.asr_crystal.out",
    )
    assert els12 == els9

    gamma12 = json.loads((ROOT / "data/gamma_optical_v11.json").read_text())["modes"]
    pr = json.loads((ROOT / "data/pairing_v11.json").read_text())
    q332 = pr["systems"]["limg_pbe_q332"]
    lam9_gamma = q332["modes"][0]["lambdas"]["0.015"]

    overlap = np.zeros((21, 21), dtype=float)
    for i in range(21):
        for j in range(21):
            overlap[i, j] = float(np.abs(np.vdot(e12[i], e9[j])) ** 2)

    matched_modes = []
    for m in gamma12:
        idx12 = m["mode"] - 1
        sym = m["symmetry"]
        order = np.argsort(overlap[idx12])[::-1]
        if sym == "E":
            # Match two-dimensional degenerate E subspace cleanly.
            j1, j2 = int(order[0]), int(order[1])
            sub_ov = float(overlap[idx12, j1] + overlap[idx12, j2])
            j_match = j1
        else:
            j_match = int(order[0])
            sub_ov = float(overlap[idx12, j_match])
        assert sub_ov > 0.99
        matched_modes.append(
            {
                "mode_12x12x4": m["mode"],
                "irrep": "A_1" if sym == "A1" else "E",
                "freq_12x12x4_cm1": round(float(f12[idx12]), 2),
                "lambda_gamma_12x12x4": round(float(m["lambda_gamma"]), 4),
                "matched_mode_9x9x4": j_match + 1,
                "freq_9x9x4_cm1": round(float(f9[j_match]), 2),
                "lambda_gamma_9x9x4": round(float(lam9_gamma[j_match]), 4),
                "subspace_overlap": round(sub_ov, 4),
            }
        )

    # Kohn-softening bounds on Allen-Dynes estimates at sigma = 0.015 Ry.
    modes = q332["modes"]
    stars = q332["star_weights"]

    def eval_scenario(override_fn=None):
        c, w = [], []
        for q, st in zip(modes, stars):
            for nu, (freq, lam) in enumerate(
                zip(q["frequencies_cm1"], q["lambdas"]["0.015"])
            ):
                if (q["iq"] == 1 and nu < 3) or freq <= 10 or lam <= 0:
                    continue
                if override_fn is not None:
                    freq, lam = override_fn(q["iq"], nu, freq, lam)
                c.append(lam * st / sum(stars))
                w.append(freq * 1.438776877)
        lam_bz = sum(c)
        wlog = math.exp(sum(v * math.log(wi) for v, wi in zip(c, w)) / lam_bz)
        w2 = math.sqrt(sum(v * wi**2 for v, wi in zip(c, w)) / lam_bz)
        return {
            "lambda_BZ": round(lam_bz, 4),
            "omega_log_K": round(wlog, 2),
            "omega_2_K": round(w2, 2),
            "Tc_mu010_K": round(ad(lam_bz, wlog, w2, 0.10), 2),
            "Tc_mu013_K": round(ad(lam_bz, wlog, w2, 0.13), 2),
        }

    zb = json.loads((ROOT / "data/zone_boundary_A_M_disorder_cdw.json").read_text())
    freq_A_884_pbe = 631.52
    freq_A_884_pbesol = 595.83
    assert freq_A_884_pbe in zb["zone_boundary_A_check"]["checks"]["LiMgAlO2B2_S2_pbe"]["all_freqs_cm1"]
    assert freq_A_884_pbesol in zb["wave3a_highsym_A_M"]["high_sym_dfpt"]["LiMgAlO2B2_S2_A_pbesol"]["all_freqs_cm1"]

    kohn_scenarios = {
        "baseline_9x9x4_dyn": eval_scenario(),
        "pure_frequency_softening_fixed_lambda": eval_scenario(
            lambda iq, nu, f, l: (489.78, l)
            if (iq == 1 and nu in (19, 20))
            else ((freq_A_884_pbe, l) if (iq == 2 and nu in (19, 20)) else (f, l))
        ),
        "gamma_12x12x4_actual_mode_substitution": eval_scenario(
            lambda iq, nu, f, l: (489.78, 4.2396)
            if (iq == 1 and nu in (19, 20))
            else (f, l)
        ),
        "fixed_bare_matrix_element_scaling": eval_scenario(
            lambda iq, nu, f, l: (489.78, l * (f / 489.78) ** 2)
            if (iq == 1 and nu in (19, 20))
            else (
                (freq_A_884_pbe, l * (f / freq_A_884_pbe) ** 2)
                if (iq == 2 and nu in (19, 20))
                else (f, l)
            )
        ),
    }

    # q-star phase-space breakdown at sigma = 0.015 Ry.
    q_star_contrib = {}
    for q, st in zip(modes, stars):
        vals = [
            lam
            for nu, (freq, lam) in enumerate(
                zip(q["frequencies_cm1"], q["lambdas"]["0.015"])
            )
            if not (q["iq"] == 1 and nu < 3) and freq > 10 and lam > 0
        ]
        q_star_contrib[f"iq{q['iq']}"] = {
            "star_weight": st,
            "sum_lambda_q": round(sum(vals), 4),
            "weighted_lambda_contribution": round(sum(vals) * st / sum(stars), 4),
        }

    # Electronic Band-12 3D pocket and C3v avoided-crossing metrics.
    es = json.loads((ROOT / "data/electronic_spectra_v11.json").read_text())[
        "LiMgAlO2B2_S2"
    ]
    bands = np.array(es["bands_eV"], dtype=float)
    kcryst = np.array(es["k_crystal"], dtype=float)
    gm_gap = float(np.min(bands[12, 0:25] - bands[11, 0:25]))
    kg_gap = float(np.min(bands[12, 48:73] - bands[11, 48:73]))
    # Linear crossing along Gamma -> A (indices 72..96) for Band 12
    ga_b12 = bands[11, 72:97]
    ga_kz = kcryst[72:97, 2]
    idx_cross = int(np.where(np.diff(np.sign(ga_b12)) != 0)[0][0])
    kz_cross = float(
        ga_kz[idx_cross]
        - ga_b12[idx_cross]
        * (ga_kz[idx_cross + 1] - ga_kz[idx_cross])
        / (ga_b12[idx_cross + 1] - ga_b12[idx_cross])
    )
    # Linear crossing along Gamma -> M (indices 0..24) and K -> Gamma (48..72) for Band 13 (sigma cylinder)
    gm_b13 = bands[12, 0:25]
    gm_kx = kcryst[0:25, 0]
    dist_tpiba = np.array(es["distance_2pi_over_a"], dtype=float)
    idx_kf = int(np.where(np.diff(np.sign(gm_b13)) != 0)[0][0])
    t_gm = -gm_b13[idx_kf] / (gm_b13[idx_kf + 1] - gm_b13[idx_kf])
    kf_gm = float(gm_kx[idx_kf] + t_gm * (gm_kx[idx_kf + 1] - gm_kx[idx_kf]))
    kg_b13 = bands[12, 48:73]
    idx_kg = int(np.where(np.diff(np.sign(kg_b13)) != 0)[0][0])
    t_kg = -kg_b13[idx_kg] / (kg_b13[idx_kg + 1] - kg_b13[idx_kg])
    dk_kg_tpiba = abs(
        (dist_tpiba[48 + idx_kg] + t_kg * (dist_tpiba[48 + idx_kg + 1] - dist_tpiba[48 + idx_kg]))
        - dist_tpiba[72]
    )
    kf_gk_b1 = float(dk_kg_tpiba / (2.0 / math.sqrt(3.0)))

    # Non-adiabatic crossover q_NA = hbar*omega_E / (hbar*v_F) along Gamma -> M
    a_ang = 2.98306
    b1_inv_ang = (2.0 / math.sqrt(3.0)) * (2.0 * math.pi / a_ang)
    dk_step_inv_ang = (dist_tpiba[idx_kf + 1] - dist_tpiba[idx_kf]) * (2.0 * math.pi / a_ang)
    hbar_vf_gm_ev_ang = float(abs(gm_b13[idx_kf + 1] - gm_b13[idx_kf]) / dk_step_inv_ang)
    cm1_to_ev = 1.0 / 8065.543937
    q_na_490_b1 = float((489.78 * cm1_to_ev / hbar_vf_gm_ev_ang) / b1_inv_ang)
    q_na_830_b1 = float((830.00 * cm1_to_ev / hbar_vf_gm_ev_ang) / b1_inv_ang)
    area_2kf_pct = float(100.0 * (math.pi * (2.0 * kf_gm * (2.0 / math.sqrt(3.0))) ** 2) / (2.0 / math.sqrt(3.0)))

    # Displacement-weighted vs mass-weighted polarization participation by window.
    bins = [(0, 150), (150, 400), (400, 600), (600, 2000)]
    win_disp = {el: np.zeros(4) for el in ATOM_MASSES_AMU}
    win_mass = {el: np.zeros(4) for el in ATOM_MASSES_AMU}
    for q, st in zip(modes, stars):
        for nu, (freq, lam, p_disp) in enumerate(
            zip(
                q["frequencies_cm1"],
                q["lambdas"]["0.015"],
                q["displacement_participation"],
            )
        ):
            if (q["iq"] == 1 and nu < 3) or freq <= 10 or lam <= 0:
                continue
            pd = np.array(p_disp, dtype=float)
            pm = (pd * masses) / np.sum(pd * masses)
            wt = lam * st / sum(stars)
            for j, (lo, hi) in enumerate(bins):
                if lo <= freq < hi:
                    for el, wd, wm in zip(els9, pd, pm):
                        win_disp[el][j] += wt * wd
                        win_mass[el][j] += wt * wm

    tot_lam = float(sum(np.sum(v) for v in win_disp.values()))
    participation = {
        "window_labels_cm1": ["<150", "150-400", "400-600", ">600"],
        "displacement_norm_by_element": {
            el: [round(float(x), 5) for x in win_disp[el]] for el in ["B", "Li", "Mg", "Al", "O"]
        },
        "mass_polarization_norm_by_element": {
            el: [round(float(x), 5) for x in win_mass[el]] for el in ["B", "Li", "Mg", "Al", "O"]
        },
        "total_element_fraction_displacement_pct": {
            el: round(100.0 * float(np.sum(win_disp[el])) / tot_lam, 2)
            for el in ["B", "Li", "O", "Mg", "Al"]
        },
        "total_element_fraction_mass_polarization_pct": {
            el: round(100.0 * float(np.sum(win_mass[el])) / tot_lam, 2)
            for el in ["B", "Li", "O", "Mg", "Al"]
        },
        "li_400_600_fraction_displacement_pct": round(
            100.0 * float(win_disp["Li"][2] / np.sum(win_disp["Li"])), 2
        ),
        "li_400_600_fraction_mass_polarization_pct": round(
            100.0 * float(win_mass["Li"][2] / np.sum(win_mass["Li"])), 2
        ),
    }

    # 2x2x1 defect supercell provenance, oxide reduction limits, and multi-protocol DOS audit
    hp = json.loads((ROOT / "data/hull38_pressure_defects_epitaxy.json").read_text())
    h_ref = json.loads((ROOT / "data/hull_reference_v11.json").read_text())
    tg_cal = json.loads((ROOT / "data/twogap_eliashberg_calibration.json").read_text())
    al_ga = json.loads((ROOT / "data/p3m1_s2_gamma_and_al_ga_controls.json").read_text())
    m4 = hp["module4_defects_disorder_afm"]
    d_limg = m4["LiMgAlO2B2_S2"]
    pristine_dos = float(d_limg["pristine_2x2x1"]["dos_Ef_per_B2"])

    pool_map = {p["tag"]: p for p in h_ref["pool"]}
    e_al = pool_map["Al_fcc"]["E_Ha_per_atom"]
    p_cor = pool_map["Al2O3_corundum"]
    mu_o_al2o3_ha = (p_cor["F_cell_Ha"] / (p_cor["nat"] / 10.0) - 4.0 * e_al) / 6.0
    dmu_o_al2o3_ev = float((mu_o_al2o3_ha - m4["O2_triplet_Ha_per_atom"]) * 27.211386245988)

    idx_e0 = min(range(len(es["energy_eV"])), key=lambda i: abs(es["energy_eV"][i]))
    dos_audit = {
        "sc221_k3x3x2_prim6x6x2_fd0005Ry": pristine_dos,
        "prim_k18x18x8_gauss012eV": round(float(es["total_dos"][idx_e0]) / 2.0, 4),
        "prim_k18x18x8_fd0015Ry": tg_cal["band_resolved_dos_0015Ry"]["LiMgAlO2B2_S2_PBE"]["N_tot_spin_eV_cell"],
        "sc211_k6x12x4_prim12x12x4_fd0015Ry": round(float(h_ref["mix50"]["ordered_matched_N_EF_per_B2"]), 4),
        "prim_k12x12x4_mv_cold": al_ga["candidates"]["LiMgAlO2B2_S2"]["dos"]["N_EF_per_cell"],
    }

    defect_provenance = {
        "supercell": "2x2x1 (28 atoms pristine; 27 atoms single vacancy)",
        "k_mesh": [3, 3, 2],
        "primitive_equivalent_k_mesh": [6, 6, 2],
        "occupations": "Fermi-Dirac, degauss = 0.005 Ry",
        "cutoffs_Ry": [60, 480],
        "pristine_2x2x1_F_Ha": d_limg["pristine_2x2x1"]["F_Ha"],
        "pristine_2x2x1_dos_Ef_per_B2": pristine_dos,
        "pristine_ledger_note": "Static reference SCF run completed normally (JOB DONE, -736.78746233 Ry = -368.39373117 Ha); batch ledger status label reflected absence of a BFGS relaxation banner on an SCF job.",
        "mu_O_rich_Ha": m4["O2_triplet_Ha_per_atom"],
        "mu_O_poor_Li2O_limit_Ha": m4["mu_O_poor_Li2O_Ha"],
        "delta_mu_O_poor_eV": round(
            (m4["mu_O_poor_Li2O_Ha"] - m4["O2_triplet_Ha_per_atom"]) * 27.211386245988,
            4,
        ),
        "delta_mu_O_Al_Al2O3_reduction_limit_eV": round(dmu_o_al2o3_ev, 4),
        "V_O1_Ef_at_Al2O3_limit_eV": round(float(d_limg["V_O1_vacancy"]["Ef_O_rich_eV"] + dmu_o_al2o3_ev), 3),
        "V_O2_Ef_at_Al2O3_limit_eV": round(float(d_limg["V_O2_vacancy"]["Ef_O_rich_eV"] + dmu_o_al2o3_ev), 3),
        "hp_22phase_subset_0GPa_H_hull_meV_atom": hp["module2_high_pressure_enthalpy"]["candidate_hull_vs_P"]["0"]["LiMgAlO2B2_S2"]["H_hull_meV_per_atom"],
        "epitaxial_substrate_mismatch_pct": {
            "TiB2_0001_a3.030A": round(100.0 * (3.030 - a_ang) / a_ang, 2),
            "4H_SiC_0001_a3.073A": round(100.0 * (3.073 - a_ang) / a_ang, 2),
        },
        "multi_protocol_N_EF_per_spin_per_B2": dos_audit,
        "defects": {
            k: {
                "Ef_O_poor_eV": d_limg[k]["Ef_O_poor_eV"],
                "Ef_O_rich_eV": d_limg[k]["Ef_O_rich_eV"],
                "dos_Ef_per_B2": d_limg[k]["dos_Ef_per_B2"],
                "dos_ratio_vs_pristine": round(float(d_limg[k]["dos_Ef_per_B2"]) / pristine_dos, 4),
                "legacy_threshold_flag": d_limg[k]["metallic_preserved"],
            }
            for k in [
                "V_O1_vacancy",
                "V_O2_vacancy",
                "V_Li_vacancy",
                "antisite_Li_Al",
                "antisite_Li_Mg",
            ]
        },
    }

    out = {
        "sternheimer_scf_grids": {
            "limg_pbe_q332": {
                "coarse_scf_k_mesh": [9, 9, 4],
                "dense_elph_k_mesh": [18, 18, 8],
                "smearing": "Fermi-Dirac 0.005 Ry",
                "gamma_B_E_freq_cm1": 830.00,
                "A_B_E_freq_cm1": 830.11,
            },
            "limg_pbe_gamma_simple": {
                "coarse_scf_k_mesh": [12, 12, 4],
                "smearing": "Fermi-Dirac 0.005 Ry",
                "gamma_B_E_freq_cm1": 489.78,
            },
            "limg_pbe_direct_A": {
                "coarse_scf_k_mesh": [8, 8, 4],
                "smearing": "Fermi-Dirac 0.005 Ry",
                "A_B_E_freq_cm1": 631.52,
            },
            "limg_pbesol_q331": {
                "coarse_scf_k_mesh": [9, 9, 3],
                "dense_elph_k_mesh": [18, 18, 6],
                "smearing": "Fermi-Dirac 0.005 Ry",
                "gamma_B_E_freq_cm1": 840.78,
            },
            "limg_pbesol_direct_A": {
                "coarse_scf_k_mesh": [8, 8, 4],
                "smearing": "Fermi-Dirac 0.005 Ry",
                "A_B_E_freq_cm1": 595.83,
            },
        },
        "gamma_eigenvector_matched_modes": matched_modes,
        "kohn_softening_allen_dynes_sensitivity": kohn_scenarios,
        "q_star_phase_space_sigma0015": {
            "sigma_cylinder_kF_along_Gamma_M_b1": round(kf_gm, 4),
            "sigma_cylinder_kF_along_Gamma_K_b1": round(kf_gk_b1, 4),
            "two_kF_along_Gamma_M_b1": round(2.0 * kf_gm, 4),
            "two_kF_disk_2D_BZ_area_pct": round(area_2kf_pct, 2),
            "hbar_vF_Gamma_M_eV_ang": round(hbar_vf_gm_ev_ang, 3),
            "nonadiabatic_q_NA_490cm1_b1": round(q_na_490_b1, 4),
            "nonadiabatic_q_NA_830cm1_b1": round(q_na_830_b1, 4),
            "q3_norm_b1": round(1.0 / 3.0, 4),
            "stars": q_star_contrib,
        },
        "polar_C3v_band_topology": {
            "band12_Gamma_eV": round(float(bands[11, 72]), 4),
            "band12_A_eV": round(float(bands[11, 96]), 4),
            "band12_Gamma_to_A_dispersion_eV": round(
                float(bands[11, 96] - bands[11, 72]), 4
            ),
            "band12_EF_crossing_kz_cstar": round(kz_cross, 4),
            "sigma_doublet_Gamma_eV": round(float(bands[12, 72]), 4),
            "sigma_doublet_A_eV": round(float(bands[12, 96]), 4),
            "avoided_crossing_min_gap_Gamma_M_eV": round(gm_gap, 4),
            "avoided_crossing_min_gap_K_Gamma_eV": round(kg_gap, 4),
        },
        "modal_participation_comparison": participation,
        "defect_supercell_provenance": defect_provenance,
    }
    (ROOT / "data/kohn_anomaly_and_defects_v11.json").write_text(
        json.dumps(out, indent=2) + "\n"
    )
    print(
        "Wrote data/kohn_anomaly_and_defects_v11.json:",
        f"kF={kf_gm:.4f} b1, 2kF={2*kf_gm:.4f} b1, kz_cross={kz_cross:.4f} c*,",
        f"GM_gap={gm_gap:.4f} eV, KG_gap={kg_gap:.4f} eV",
    )


if __name__ == "__main__":
    main()
