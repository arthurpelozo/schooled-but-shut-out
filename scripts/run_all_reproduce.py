"""Reproducibility run (ANALYSIS_LOG #47): re-run the analysis chain (scripts 170-249, then 231) from raw data,
each script in a fresh process, and compare every output file numerically with a snapshot of the outputs
taken before the run.

Usage: python run_all_reproduce.py snapshot   (copy current outputs to _repro_baseline_<date>/)
       python run_all_reproduce.py run        (run the chain; logs to _repro_logs_<date>/)
       python run_all_reproduce.py compare    (diff outputs vs baseline; writes REPRODUCIBILITY_REPORT json)
Tolerance: abs 1e-9 or rel 1e-9 on numbers; strings must match exactly; added/missing keys reported.
A file the run did not rewrite (same modification time as its snapshot copy) is reported as NOT REWRITTEN, not as
IDENTICAL, so that only outputs the chain actually regenerated count as reproduced.
"""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import time
import platform
import importlib.metadata as md

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
TAG = "2026_12_03_final"
BASE = OUT / f"_repro_baseline_{TAG}"
LOGS = OUT / f"_repro_logs_{TAG}"
PY = sys.executable
RSCRIPT = r"C:\Program Files\R\R-4.5.1\bin\Rscript.exe"
CHAIN = ["170_gateA_official_outcomes.py", "172_gateA_preparation_premise.py", "173_gateA_completion.py", "174_sanity_S8_elnino_oc_baseline.py",
         "180_gateB_divergence.py", "181_gateB_completion.py", "190_gateC_mechanisms.py", "191_E4_age_profile_validation.py",
         "192_gateC_completion.py", "193_gateC_followups.py", "194_challenge_checks.py", "195_new_analyses_literature.py",
         "196_agricultural_buffer.py", "197_E4_bounds.py", "198_causal_why.py", "199_site_exposure_and_validity.py",
         "200_ste_posthoc_sensitivity.py", "201_exam_did_welfare_hump.py", "202_household_enterprise_exposure.py",
         "203_education_storyline.py", "204_crosscountry_education_insurance.py", "205_esps5_national_education.py",
         "206_exposure_retest_and_model_checks.py", "207_ess3_vs_esps5_national_change.py", "208_crosscountry_sector_exposure.py", "208b_crosscountry_exposure_posthoc.py",
         "209_nigeria_external_test.py", "210a_export_dmp_input.py", "210b_dmp_sensitivity.R", "210c_dmp_frontier_posthoc.R", "211_audit_netting_fixes.py", "212_documented_checks.py", "213_robustness_headlines.py", "214_expected_vs_realised_channels.py", "215_formal_model_validation.py", "216_interim_national_2013_2021.py", "217_crosscountry_series_break_robustness.py", "218_urban_series_2013_2022.py", "219_bumping_job_ladder.py", "220_entry_vs_separation.py", "221_time_reallocation_by_sex.py", "222_model_calibration_counterfactual.py", "223_dhs_ingest.py", "224_dhs_national_validation.py", "225_dhs_zone_conflict_did.py", "226_conflict_revision_diagnostics.py", "227_yl_conflict_attribution_by_region.py", "228_why_differ_from_literature.py", "229_final_audit_checks.py", "230_tigray_comparison_consistency.py", "232_calibration_bins.py", "233_tigray_levels_se.py", "234_schooling_slopes_and_overlap.py", "235_self_employment_earnings.py", "236_demand_vs_crowding.py", "237_protection_outside_gate.py", "238_age_profile_and_attrition.py", "239_numeracy_falsification.py", "240_pay_and_work_measurement.py", "241_divergence_by_war_exposure.py", "242_numeracy_older_cohort.py", "243_period_size_and_last_week_items.py", "244_confidence_sets_and_margins.py", "245_prices_reweighting_and_capability.py", "246_informality_interaction.py", "247_food_prices_and_business.py", "248_incidence_robustness_and_benchmark.py", "249_ess_preshock_job_loss.py", "231_paper_exhibits.py"]
TOL = 1e-9


def snapshot():
    assert not BASE.exists(), f"{BASE} exists; refusing to overwrite a baseline"
    BASE.mkdir()
    n = 0
    for f in OUT.iterdir():
        if f.is_file() and f.suffix in (".json", ".csv") and not f.name.startswith("REPRODUCIBILITY_REPORT"):
            shutil.copy2(f, BASE / f.name); n += 1
    print("snapshot files:", n)


def run():
    LOGS.mkdir(exist_ok=True)
    env = {"python": sys.version, "platform": platform.platform(),
           "packages": {p: md.version(p) for p in ("numpy", "pandas", "scipy", "pyreadstat", "scikit-learn", "statsmodels") if _has(p)}}
    status = {}
    for s in CHAIN:
        cmd = [RSCRIPT, s] if s.endswith(".R") else [PY, s]
        t0 = time.time()
        p = subprocess.run(cmd, cwd=ROOT / "scripts", capture_output=True, text=True, encoding="utf-8", errors="replace")
        dt = time.time() - t0
        (LOGS / f"{s}.log").write_text(p.stdout[-20000:] + "\n--- STDERR ---\n" + p.stderr[-20000:], encoding="utf-8")
        status[s] = {"exit": p.returncode, "seconds": round(dt, 1)}
        print(f"{s:45s} exit={p.returncode} {dt:7.1f}s", flush=True)
    (LOGS / "run_status.json").write_text(json.dumps({"env": env, "status": status}, indent=1), encoding="utf-8")


def _has(p):
    try:
        md.version(p); return True
    except md.PackageNotFoundError:
        return False


def diff(a, b, path, out):
    if isinstance(a, dict) and isinstance(b, dict):
        for k in set(a) | set(b):
            if k not in a: out.append((path + "/" + str(k), "added in rerun"))
            elif k not in b: out.append((path + "/" + str(k), "missing in rerun"))
            else: diff(a[k], b[k], path + "/" + str(k), out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b): out.append((path, f"list length {len(a)} -> {len(b)}"))
        for i, (x, y) in enumerate(zip(a, b)): diff(x, y, f"{path}[{i}]", out)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        if not (abs(a - b) <= TOL or abs(a - b) <= TOL * max(abs(a), abs(b))):
            out.append((path, f"{a} -> {b}"))
    elif a != b:
        out.append((path, f"{str(a)[:60]} -> {str(b)[:60]}"))


def compare():
    import pandas as pd
    rep = {}
    for f in sorted(BASE.iterdir()):
        new = OUT / f.name
        if not new.exists():
            rep[f.name] = {"status": "NOT REGENERATED"}; continue
        if f.suffix == ".json":
            out = []
            diff(json.loads(f.read_text(encoding="utf-8")), json.loads(new.read_text(encoding="utf-8")), "", out)
        else:
            a, b = pd.read_csv(f), pd.read_csv(new)
            out = [] if a.shape == b.shape and ((a.select_dtypes("number") - b.select_dtypes("number")).abs().fillna(0).to_numpy() <= 1e-9).all() and a.select_dtypes(exclude="number").equals(b.select_dtypes(exclude="number")) else [("csv", f"shape {a.shape} -> {b.shape} or values differ")]
        rewritten = f.stat().st_mtime != new.stat().st_mtime
        status = ("IDENTICAL" if not out else "DIFFERS") if rewritten else "NOT REWRITTEN"
        rep[f.name] = {"status": status, "n_diffs": len(out), "first_diffs": out[:15], "unchanged_since_snapshot": not rewritten}
    (OUT / f"REPRODUCIBILITY_REPORT_{TAG}.json").write_text(json.dumps(rep, indent=1), encoding="utf-8")
    for k, v in rep.items():
        print(f"{k:60s} {v['status']:16s} {v.get('n_diffs', '')}")


if __name__ == "__main__":
    {"snapshot": snapshot, "run": run, "compare": compare}[sys.argv[1]]()
