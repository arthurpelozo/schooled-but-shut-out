"""Calibrated counterfactual of the gate-plus-queue model: gate, demand, and their interaction (ANALYSIS_LOG #68).
PRE-SPECIFIED BEFORE COMPUTING (21 Nov 2026). ILLUSTRATIVE CALIBRATION, NOT AN ESTIMATE.

Purpose: B39 could not test the gate x demand interaction (P4(iii)/G1) with 18 sites. The model (215)
can quantify, under its stated assumptions, how much of the YC divergence comes from the tighter exit
gate, from weaker labour demand, and from the two together.

Model: the 215 simulation (achievement a ~ N(0,1); schooling high with P = Phi(b a + kappa); gate pass
probability Phi((a - g)/sigma_g) for high-s youth; failers wait if rho pi(a) V_post - c_W > V_L(J);
everyone else queues for J jobs ranked by z = lam_s 1[high s] + lam_z (a + eps)). Mirrored here with a
slope b, so that P(high maths | more schooled) matches the data; a regression check asserts that with
b = 1 the mirror reproduces 215's run() exactly.
Environments (the key choice): the OC environment E_O is fitted to the OC-model EXPECTED moments of the
YC population (YC X under OC relations); the YC environment E_Y to the YC REALISED moments. Composition is
then held at the YC, and the model decomposes exactly the paper's estimand (E1, realised minus expected).
Moments (Ethiopia, Gate B sample; more-schooled half = high s, maths halves = a halves; OTHER enrolled
excluded and states renormalised within each cell):
  POST | high s, high a;  POST | high s, low a;  NEET | high s, high a;  NEET | high s, low a;  NEET | low s.
  Parameters fitted per environment: g and J (grid then local refinement). Fixed: b (from data, common),
  kappa = 0 (median split), and the 215 BASE values sigma_g 0.5, rho 0.9, V_post 1, c_W 0.15, lam_s 1,
  lam_z 1, sd_eps 0.7.
Two variants (219 found that displaced high achievers moved mainly into non-rival family-farm work):
  A  all work is rival (the 215 model as is): the interaction is an UPPER BOUND on rivalry.
  B  only non-farm work is rival: model 'hired' = data work excluding own-farm work; model 'NEET' = data
     NEET + own-farm work. Farm work is treated as a fallback outside the queue.
Counterfactuals for each variant (outcome: NEET | high s, low a, the low achievers; also high a, POST high a,
and NEET | low s):  base = m(E_O); full = m(E_Y); gate only = m(g_Y, J_O); demand only = m(g_O, J_Y);
interaction = full - gate - demand + base.
Pre-set rules:
  Fit: acceptable if every moment is within 5pp in both environments; otherwise the model stays
       qualitative and only the fit failure is reported.
  Robustness: re-calibrate with sigma_g in {0.3, 1.0}, sd_eps in {0.4, 1.2}, c_W in {0.05, 0.3} (one at a
       time) and report the range of the gate / demand / interaction shares.
  Wording: 'illustrative calibration'; shares are model implications under stated assumptions.
N = 100,000 for fitting, 400,000 for the reported counterfactuals; seed fixed (common random numbers).
Aggregates only.
"""
import importlib.util
import json
import warnings
from pathlib import Path
import numpy as np
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[1]


def load(name, file):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / file)
    m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
    return m


m215 = load("m215", "215_formal_model_validation.py")
m214 = load("m214", "214_expected_vs_realised_channels.py")
OUT = m214.OUT
SEED = 20261121
BASE = dict(m215.BASE, b=1.0)


def simulate(p, N, seed=SEED):
    """Mirror of 215.simulate with schooling slope b; returns group moments."""
    rng = np.random.default_rng(seed)
    a = rng.standard_normal(N)
    high = rng.random(N) < norm.cdf(p["b"] * a + p["kappa"])
    passed = high & (rng.random(N) < norm.cdf((a - p["g"]) / p["sigma_g"]))
    post = passed; fail = high & ~passed
    vw = p["rho"] * norm.cdf((a - p["g"]) / p["sigma_g"]) * p["V_post"] - p["c_W"]
    def f(v):
        q = ~post & ~(fail & (vw > v))
        return min(1.0, p["J"] / q.mean()) - v
    lo, hi = 0.0, 1.0
    if f(hi) >= 0:
        vl = 1.0
    else:
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if f(mid) > 0: lo = mid
            else: hi = mid
        vl = 0.5 * (lo + hi)
    wait = fail & (vw > vl); queue = ~post & ~wait
    z = p["lam_s"] * high + p["lam_z"] * (a + p["sd_eps"] * rng.standard_normal(N))
    zq = np.where(queue, z, -np.inf); n_jobs = int(round(p["J"] * N))
    if n_jobs < queue.sum():
        thr = np.partition(zq, -n_jobs)[-n_jobs]; hired = queue & (zq >= thr)
    else:
        hired = queue.copy()
    neet = ~post & ~hired
    hia = a >= np.median(a)
    g = lambda m: float(m.mean()) if m.size else np.nan
    return {"POST_hs_ha": g(post[high & hia]), "POST_hs_la": g(post[high & ~hia]),
            "NEET_hs_ha": g(neet[high & hia]), "NEET_hs_la": g(neet[high & ~hia]), "NEET_ls": g(neet[~high]),
            "WAIT_hs": g(wait[high]), "P_ha_given_hs": g(hia[high]), "V_L": vl,
            "_raw": {"POST": post.mean(), "NEET": neet.mean(), "wait": wait.mean()}}


def regression_check():
    m215.N = 100_000
    r = m215.run()
    p = dict(BASE); s = simulate(p, 100_000, seed=m215.SEED)
    assert abs(s["_raw"]["POST"] - r["POST"]) < 1e-12 and abs(s["_raw"]["NEET"] - r["NEET"]) < 1e-12 and abs(s["V_L"] - r["V_L"]) < 1e-12, "mirror differs from 215"


def data_moments():
    d, xc = m214.prep()
    d["FARM"] = ((d.WORK == 1) & (d.sector == "farm_self")).astype(float)
    cells = {"hs_ha": lambda z: ((z.hg == 1) & (z.hm == 1)).to_numpy(), "hs_la": lambda z: ((z.hg == 1) & (z.hm == 0)).to_numpy(),
             "ls": lambda z: (z.hg == 0).to_numpy()}
    out = {}
    for y in ("POST", "OTHER", "WORK", "NEET_s", "FARM"):
        r, oc = m214.res_all(d, xc, y)
        for k, m in cells.items():
            mm = m(d) & ~oc
            act = d[y].to_numpy(float)[mm].mean()
            out.setdefault("realised", {}).setdefault(k, {})[y] = float(act)
            out.setdefault("expected", {}).setdefault(k, {})[y] = float(act - r[mm].mean())
    hs = d[(d.yc == 1) & (d.hg == 1)]
    out["P_highmaths_given_moreschooled_YC"] = float(hs.hm.mean())
    out["n_yc"] = {k: int((m(d) & (d.yc == 1).to_numpy()).sum()) for k, m in cells.items()}
    return out


def targets(mom, variant):
    """Renormalise excluding OTHER; variant B moves own-farm work into the model's NEET."""
    t = {}
    for k in ("hs_ha", "hs_la", "ls"):
        c = mom[k]; den = 1 - c["OTHER"]
        neet = c["NEET_s"] + (c["FARM"] if variant == "B" else 0.0)
        t[k] = {"POST": c["POST"] / den, "NEET": neet / den}
    return {"POST_hs_ha": t["hs_ha"]["POST"], "POST_hs_la": t["hs_la"]["POST"], "NEET_hs_ha": t["hs_ha"]["NEET"],
            "NEET_hs_la": t["hs_la"]["NEET"], "NEET_ls": t["ls"]["NEET"]}


KEYS = ["POST_hs_ha", "POST_hs_la", "NEET_hs_ha", "NEET_hs_la", "NEET_ls"]


def loss(s, t, keys=KEYS):
    return sum((100 * (s[k] - t[k])) ** 2 for k in keys)


def fit(t, fixed, N=100_000):
    p = dict(BASE, **fixed)
    gs = np.linspace(-1.5, 2.5, 81)
    lg = [loss(simulate(dict(p, g=g, J=0.6), N), t, ["POST_hs_ha", "POST_hs_la"]) for g in gs]
    g0 = gs[int(np.argmin(lg))]
    Js = np.linspace(0.15, 0.99, 85)
    lj = [loss(simulate(dict(p, g=g0, J=J), N), t) for J in Js]
    J0 = Js[int(np.argmin(lj))]
    best = (np.inf, g0, J0)
    for g in np.linspace(g0 - 0.1, g0 + 0.1, 11):
        for J in np.linspace(max(0.05, J0 - 0.02), min(0.999, J0 + 0.02), 11):
            L = loss(simulate(dict(p, g=g, J=J), N), t)
            if L < best[0]: best = (L, g, J)
    s = simulate(dict(p, g=best[1], J=best[2]), N)
    return {"g": float(best[1]), "J": float(best[2]), "loss": float(best[0]),
            "fit_pp": {k: [round(100 * t[k], 2), round(100 * s[k], 2)] for k in KEYS},
            "max_abs_dev_pp": float(max(abs(100 * (s[k] - t[k])) for k in KEYS))}


def counterfactual(fo, fy, fixed, N=400_000):
    p = dict(BASE, **fixed)
    m = lambda g, J: simulate(dict(p, g=g, J=J), N)
    base, full = m(fo["g"], fo["J"]), m(fy["g"], fy["J"])
    gate, dem = m(fy["g"], fo["J"]), m(fo["g"], fy["J"])
    out = {}
    for k in ("NEET_hs_la", "NEET_hs_ha", "POST_hs_ha", "NEET_ls", "WAIT_hs"):
        tot = full[k] - base[k]; gt = gate[k] - base[k]; dm = dem[k] - base[k]; ia = tot - gt - dm
        out[k] = {"base_pct": 100 * base[k], "full_pct": 100 * full[k], "total_pp": 100 * tot, "gate_only_pp": 100 * gt,
                  "demand_only_pp": 100 * dm, "interaction_pp": 100 * ia,
                  "shares_of_total": {"gate": gt / tot, "demand": dm / tot, "interaction": ia / tot} if abs(tot) > 1e-6 else None}
    return out


def b_for_share(target, N=200_000):
    bs = np.linspace(0.2, 1.5, 131)
    sh = [simulate(dict(BASE, b=b), N)["P_ha_given_hs"] for b in bs]
    return float(bs[int(np.argmin([abs(x - target) for x in sh]))])


def main():
    warnings.filterwarnings("error", category=RuntimeWarning)
    regression_check()
    mom = data_moments()
    b = b_for_share(mom["P_highmaths_given_moreschooled_YC"])
    res = {"prespecified_in_docstring": True, "illustrative_calibration": True, "data_moments": mom, "b": b}
    specs = {"base": {}, "sigma_g_0.3": {"sigma_g": 0.3}, "sigma_g_1.0": {"sigma_g": 1.0}, "sd_eps_0.4": {"sd_eps": 0.4},
             "sd_eps_1.2": {"sd_eps": 1.2}, "c_W_0.05": {"c_W": 0.05}, "c_W_0.3": {"c_W": 0.3}}
    for variant in ("A", "B"):
        tO, tY = targets(mom["expected"], variant), targets(mom["realised"], variant)
        res[f"variant_{variant}"] = {"targets_pct": {"E_O_expected": {k: 100 * v for k, v in tO.items()}, "E_Y_realised": {k: 100 * v for k, v in tY.items()}}, "specs": {}}
        for name, fx in specs.items():
            fx = dict(fx, b=b)
            fo, fy = fit(tO, fx), fit(tY, fx)
            ok = max(fo["max_abs_dev_pp"], fy["max_abs_dev_pp"]) <= 5.0
            entry = {"fit_E_O": fo, "fit_E_Y": fy, "fit_acceptable": bool(ok)}
            if ok:
                entry["counterfactual"] = counterfactual(fo, fy, fx)
            res[f"variant_{variant}"]["specs"][name] = entry
            cf = entry.get("counterfactual", {}).get("NEET_hs_la")
            print(f"{variant} {name:12s} g {fo['g']:+.2f}->{fy['g']:+.2f} J {fo['J']:.3f}->{fy['J']:.3f} maxdev {fo['max_abs_dev_pp']:.1f}/{fy['max_abs_dev_pp']:.1f} "
                  + (f"| low-a NEET {cf['base_pct']:.1f}->{cf['full_pct']:.1f}: gate {cf['gate_only_pp']:+.1f} demand {cf['demand_only_pp']:+.1f} inter {cf['interaction_pp']:+.1f}" if cf else "| fit not acceptable"), flush=True)
    (OUT / "model_calibration_counterfactual_2026_11_21.json").write_text(json.dumps(res, indent=1, default=float))
    print("written")


if __name__ == "__main__":
    main()
