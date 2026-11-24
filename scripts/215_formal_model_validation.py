"""Formal gate-plus-queue model: numerical validation of the comparative statics (ANALYSIS_LOG #51).
The model is stated in CONCEPTUAL_MODEL (Section 7). This script checks, by simulation with a fixed seed,
that the propositions hold for the stated primitives. It is not an estimate.

Primitives (one cohort, mass 1):
  achievement a ~ N(0, 1); schooling s in {low, high} with P(high | a) = Phi(a + kappa), with kappa the
  expansion parameter (a higher kappa pushes more low-a youth into high schooling, i.e. dilution).
  Gate: high-s youth pass the exit exam with probability pi(a) = Phi((a - g) / sigma_g); g is the gate
  difficulty (tightening = higher g). Passers -> POST.
  Waiting: failers wait (NEET) if V_W = rho * pi(a) * V_post - c_W > V_L(J); otherwise they queue.
  Queue: everyone not in POST and not waiting competes for J jobs; employers rank by the signal
  z = lam_s * 1[high s] + lam_z * (a + eps), eps ~ N(0, sd_eps); the top J are hired; the rest -> NEET.
  Expected value of queueing V_L(J) = J / (number in the queue) (job probability).
Propositions checked (at BASE and over a 54-point grid of sigma_g, c_W, sd_eps and J levels):
  P1  dNEET/dJ < 0 for both schooling groups (no group insured).
  P2  With dilution (higher kappa, lower lam_s / lam_z), the NEET gap between low-a and high-a youth
      inside high-s rises when J falls.
  G1  Tightening the gate (higher g) lowers POST and raises the number of high-a youth in the queue,
      which lowers the job probability of low-a high-s youth (bumping).
  P4  The waiting stock rises with g, and more so when J is low (cross-difference < 0 in J).
"""
import json
from pathlib import Path
import numpy as np
from scipy.stats import norm

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results"
SEED = 20261120
N = 400_000
BASE = dict(kappa=0.0, g=0.0, sigma_g=0.5, rho=0.9, V_post=1.0, c_W=0.15, lam_s=1.0, lam_z=1.0, sd_eps=0.7, J=0.6)


def simulate(p, rng):
    a = rng.standard_normal(N)
    high = rng.random(N) < norm.cdf(a + p["kappa"])
    passed = high & (rng.random(N) < norm.cdf((a - p["g"]) / p["sigma_g"]))
    post = passed
    fail = high & ~passed
    # fixed point for V_L: the queue size depends on who waits, which depends on V_L
    # equilibrium V_L: f(v) = min(1, J / queue_share(v)) - v is decreasing in v (higher v -> fewer wait ->
    # larger queue), so bisection on [0, 1] converges; with a finite sample f is a step function and the
    # root is located to within 1e-9 (the equilibrium value at the jump)
    vw = p["rho"] * norm.cdf((a - p["g"]) / p["sigma_g"]) * p["V_post"] - p["c_W"]
    def f(v):
        q = ~post & ~(fail & (vw > v))
        return min(1.0, p["J"] / q.mean()) - v
    lo, hi = 0.0, 1.0
    assert f(lo) >= 0 >= f(hi) or f(hi) >= 0, "bracketing failed"
    if f(hi) >= 0:
        vl = 1.0
    else:
        for _ in range(60):
            mid = 0.5 * (lo + hi)
            if f(mid) > 0: lo = mid
            else: hi = mid
        vl = 0.5 * (lo + hi)
    wait = fail & (vw > vl)
    queue = ~post & ~wait
    z = p["lam_s"] * high + p["lam_z"] * (a + p["sd_eps"] * rng.standard_normal(N))
    zq = np.where(queue, z, -np.inf)
    n_jobs = int(round(p["J"] * N))
    hired = np.zeros(N, bool)
    if n_jobs < queue.sum():
        thr = np.partition(zq, -n_jobs)[-n_jobs]
        hired = queue & (zq >= thr)
    else:
        hired = queue.copy()
    neet = ~post & ~hired
    hi_a = a >= np.median(a)
    return {"POST": post.mean(), "wait": wait.mean(), "NEET": neet.mean(), "V_L": vl,
            "NEET_low_s": neet[~high].mean(), "NEET_high_s": neet[high].mean(),
            "NEET_high_s_low_a": neet[high & ~hi_a].mean(), "NEET_high_s_high_a": neet[high & hi_a].mean(),
            "job_prob_high_s_low_a_in_queue": hired[high & ~hi_a & queue].mean(), "queue_high_a_share": hi_a[queue].mean()}


def run(**kw):
    p = dict(BASE); p.update(kw)
    return simulate(p, np.random.default_rng(SEED))


def grid():
    """Robustness of the comparative statics across primitives (not a single cherry-picked point)."""
    import itertools
    global N
    n_save = N; N = 100_000
    rows = []
    for sg, cw_, se, (Jh, Jl) in itertools.product((0.3, 0.6, 1.0), (0.05, 0.15, 0.3), (0.4, 0.7, 1.2), ((0.65, 0.5), (0.55, 0.4))):
        b = dict(sigma_g=sg, c_W=cw_, sd_eps=se)
        hi, lo = run(**b, J=Jh), run(**b, J=Jl)
        dh, dl = run(**b, kappa=0.8, lam_s=0.3, J=Jh), run(**b, kappa=0.8, lam_s=0.3, J=Jl)
        e, h = run(**b, g=-0.5, J=Jl), run(**b, g=0.8, J=Jl)
        w = {(g, J): run(**b, g=g, J=J)["wait"] for g in (-0.5, 0.8) for J in (Jh, Jl)}
        gap = lambda r: r["NEET_high_s_low_a"] - r["NEET_high_s_high_a"]
        rows.append({"P1": lo["NEET_low_s"] > hi["NEET_low_s"] and lo["NEET_high_s"] > hi["NEET_high_s"],
                     "P2": gap(dl) - gap(dh) > 0,
                     "G1": h["POST"] < e["POST"] and h["job_prob_high_s_low_a_in_queue"] < e["job_prob_high_s_low_a_in_queue"],
                     "P4": (w[(0.8, Jl)] - w[(-0.5, Jl)]) >= (w[(0.8, Jh)] - w[(-0.5, Jh)]) >= 0,
                     "P4_strict": (w[(0.8, Jl)] - w[(-0.5, Jl)]) > (w[(0.8, Jh)] - w[(-0.5, Jh)]) > 0})
    N = n_save
    return {"n_points": len(rows), **{k: float(np.mean([r[k] for r in rows])) for k in ("P1", "P2", "G1", "P4", "P4_strict")}}


def main():
    res = {"primitives": BASE, "N": N, "seed": SEED}
    hiJ, loJ = run(J=0.6), run(J=0.45)
    res["P1"] = {"NEET_low_s": [hiJ["NEET_low_s"], loJ["NEET_low_s"]], "NEET_high_s": [hiJ["NEET_high_s"], loJ["NEET_high_s"]],
                 "holds": bool(loJ["NEET_low_s"] > hiJ["NEET_low_s"] and loJ["NEET_high_s"] > hiJ["NEET_high_s"])}
    gap = lambda r: r["NEET_high_s_low_a"] - r["NEET_high_s_high_a"]
    dil_hi, dil_lo = run(kappa=0.8, lam_s=0.3, J=0.6), run(kappa=0.8, lam_s=0.3, J=0.45)
    res["P2"] = {"gap_change_when_J_falls_no_dilution": gap(loJ) - gap(hiJ), "gap_change_when_J_falls_with_dilution": gap(dil_lo) - gap(dil_hi),
                 "holds": bool(gap(dil_lo) - gap(dil_hi) > 0)}
    easy, hard = run(g=-0.5, J=0.45), run(g=0.8, J=0.45)
    res["G1"] = {"POST": [easy["POST"], hard["POST"]], "queue_high_a_share": [easy["queue_high_a_share"], hard["queue_high_a_share"]],
                 "job_prob_low_a_high_s": [easy["job_prob_high_s_low_a_in_queue"], hard["job_prob_high_s_low_a_in_queue"]],
                 "holds": bool(hard["POST"] < easy["POST"] and hard["job_prob_high_s_low_a_in_queue"] < easy["job_prob_high_s_low_a_in_queue"])}
    w = {(g, J): run(g=g, J=J)["wait"] for g in (-0.5, 0.8) for J in (0.6, 0.45)}
    res["P4"] = {"wait": {f"g={g},J={J}": v for (g, J), v in w.items()},
                 "dW_dg_highJ": w[(0.8, 0.6)] - w[(-0.5, 0.6)], "dW_dg_lowJ": w[(0.8, 0.45)] - w[(-0.5, 0.45)],
                 "holds": bool(w[(0.8, 0.45)] - w[(-0.5, 0.45)] > w[(0.8, 0.6)] - w[(-0.5, 0.6)] > 0)}
    res["all_hold"] = all(res[k]["holds"] for k in ("P1", "P2", "G1", "P4"))
    res["grid_share_holding"] = grid()
    (OUT / "formal_model_validation_2026_11_20.json").write_text(json.dumps(res, indent=1, default=float))
    print(json.dumps({k: (v["holds"] if isinstance(v, dict) and "holds" in v else v) for k, v in res.items() if k not in ("primitives",)}, indent=1, default=float))
    print(json.dumps({k: res[k] for k in ("P1", "P2", "G1", "P4")}, indent=1, default=float))


if __name__ == "__main__":
    main()
