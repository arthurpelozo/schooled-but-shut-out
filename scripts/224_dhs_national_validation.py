"""National validation with DHS: youth NEET by schooling, Ethiopia 2011 / 2016 / 2024-25, Nigeria 2018 / 2023-24 (ANALYSIS_LOG #71).
PRE-SPECIFIED BEFORE ANY OUTCOME WAS READ (23 Nov 2026). Design: RESEARCH_DESIGN section 13 and deviations D21, D23, D24.
Only metadata (labels, codes, question universes) and structure (rows, regions, interview months) were inspected before.

Questions. Q1: did NEET among Ethiopian youth rise between 2016 and 2024-25, at every level of schooling (no insurance),
and faster than the pre-shock trend (2011 -> 2016)? Secondary: family formation (B35); Nigeria 2018 -> 2023-24 (A22).

Data. DHS women's (IR) and men's (MR) recodes, linked to the household-member recode (PR) on cluster, household and line
(v001/v002/v003 = hv001/hv002/hvidx). Ethiopia 2024-25 southern regions are re-aggregated to the 2016 SNNPR.
Coding (verified in the metadata check):
  work12 = worked in the last 12 months: v731 in {1, 2, 3} (mv731 in {1, 2}); 9 = missing.
  work7  = currently working: v714 == 1 (mv714 == 1); season-sensitive, secondary only.
  attend = attended school at any time in the current school year: hv121 == 2 (code 2, NOT 1); 9 = missing.
           Asked for ages 5-24 only (coded 0 for older members), so NEET is defined for ages 15-24 only (D23).
  NEET (15-24) = work12 == 0 and attend == 0.
  Education: years completed v133 in bands 0-4, 5-8, 9-11, 12+ (secondary cut: 12 and 13+); level labels v106 as robustness.
  Family (women 20-24): in union now (v501 in {1, 2}); in union by 18 (v511 < 18); first birth by 20 (v212 < 20).
Replication gate (runs first; the script stops if it fails): share of currently married women and men 15-49 employed in the
  last 12 months must match DHS's published EM_EMPM_W_EMP / EM_EMPM_M_EMP within 0.5pp in all six surveys.
Estimation. Weighted domain means (DHS weights / 1e6). Taylor linearisation with cluster (v021) totals within strata (v022),
  singleton strata centred on the grand mean; all domains of a survey estimated jointly so within-survey contrasts use their
  covariance; rounds are independent samples. Women and men are pooled by rescaling each sex's weights to that sex's weighted
  count aged 15-29 in the household roster. Cluster bootstrap (B = 300, within strata) checks the headline standard errors.
Primary tests (Holm over six): P1 change in NEET at 20-24, Ethiopia 2016 -> 2024-25, by sex; P3 insurance gradient by sex
  (change at 12+ years minus change at 0-4 years; education insures if negative); P4 acceleration by sex
  ((2016 -> 2024-25) minus (2011 -> 2016)).
P2: change by band and sex (intersection-union reading at 5%; Holm-adjusted p reported).
Secondary: 12-month work at 20-24 and 25-29 by band; within-band vs composition decomposition; family formation;
  Nigeria 2018 -> 2023-24 by band (2025 interim descriptive only, D24); conflict regions (Tigray, Amhara, Afar) vs rest.
Robustness: ages 21-23; usual residents (v135 == 1); education by v106 levels; excluding Jul-Aug 2024 interviews (school
  vacation); 2024-25 reweighted to the 2016 region x urban composition; unweighted; NEET with current work (work7), and the
  interview-month pattern of work7 vs work12 within 2024-25.
Readings (stated in advance): national support for Q1 if P1 > 0 for both sexes, no band with a significant fall and P3 not
  significantly negative; education insured if P3 significantly negative; if P1 about 0, the YL divergence is site-specific;
  if P4 about 0, the rise is a trend, not a period shock (weakens A3).
Licensed microdata (DHS terms): read in place under data_raw/restricted/; only aggregates are written.
"""
import json
import re
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
X = ROOT / "data_raw/restricted/dhs/extracted"
OUT = ROOT / "results"
SURVEYS = {"ET2011": "ET_2011_DHS", "ET2016": "ET_2016_DHS", "ET2024": "ET_2024-25_DHS",
           "NG2018": "NG_2018_DHS", "NG2024": "NG_2024_DHS", "NG2025": "NG_2025_INTERIMDHS"}
PUBLISHED = {("ET2011", "W"): 56.5, ("ET2016", "W"): 48.4, ("ET2024", "W"): 48.5, ("ET2011", "M"): 99.4, ("ET2016", "M"): 99.1, ("ET2024", "M"): 97.4,
             ("NG2018", "W"): 74.1, ("NG2024", "W"): 66.3, ("NG2025", "W"): 82.8, ("NG2018", "M"): 99.1, ("NG2024", "M"): 97.6, ("NG2025", "M"): 99.6}
BANDS = ["0-4", "5-8", "9-11", "12+"]
REGION_MAP = {"central ethiopia": "snnpr", "sidama": "snnpr", "south west ethiopia": "snnpr", "south ethiopia": "snnpr", "snnp": "snnpr",
              "snnpr": "snnpr", "oromiya": "oromia", "oromia": "oromia", "affar": "afar", "afar": "afar", "benishangul": "benishangul-gumuz",
              "benishangul-gumuz": "benishangul-gumuz", "gambela": "gambella", "gambella": "gambella", "addis adaba": "addis ababa",
              "addis ababa": "addis ababa", "tigray": "tigray", "amhara": "amhara", "somali": "somali", "harari": "harari", "dire dawa": "dire dawa"}
CONFLICT = {"tigray", "amhara", "afar"}


def find(key, rec):
    return [p for p in (X / SURVEYS[key]).rglob("*.dta") if re.search(rf"{rec}..FL\.dta$", p.name, re.I)][0]


def band(y):
    return pd.cut(y, [-1, 4, 8, 11, 99], labels=BANDS).astype(str).where(y.notna())


def load(key):
    ir_cols = ["v001", "v002", "v003", "v005", "v012", "v021", "v022", "v025", "v106", "v133", "v135", "v714", "v731", "v501", "v511", "v212", "v006", "v007"]
    mr_cols = ["mv001", "mv002", "mv003", "mv005", "mv012", "mv021", "mv022", "mv025", "mv106", "mv133", "mv135", "mv714", "mv731", "mv501", "mv006", "mv007"]
    ir = pd.read_stata(find(key, "IR"), columns=ir_cols, convert_categoricals=False)
    ir["region"] = pd.read_stata(find(key, "IR"), columns=["v024"], convert_categoricals=True).v024.astype(str).str.lower().str.strip()
    mr = pd.read_stata(find(key, "MR"), columns=mr_cols, convert_categoricals=False)
    mr["region"] = pd.read_stata(find(key, "MR"), columns=["mv024"], convert_categoricals=True).mv024.astype(str).str.lower().str.strip()
    mr.columns = [c[1:] if c.startswith("mv") else c for c in mr.columns]
    ir["female"], mr["female"] = 1, 0
    for c in ("v511", "v212"):
        mr[c] = np.nan
    d = pd.concat([ir, mr], ignore_index=True)
    w12 = d.v731.where(d.v731 != 9)
    d = pd.DataFrame({"cluster": d.v001, "hh": d.v002, "line": d.v003, "w": d.v005 / 1e6, "age": d.v012, "psu": d.v021, "strata": d.v022,
                      "urban": (d.v025 == 1).astype(int), "female": d.female, "educ_years": d.v133.where(d.v133 < 90), "educ_level": d.v106.where(d.v106 < 9),
                      "usual": (d.v135 == 1).astype(int), "work12": (w12 > 0).astype(float).where(w12.notna()),
                      "work7": (d.v714 == 1).astype(float).where(d.v714.isin([0, 1])), "v501": d.v501,
                      "married_now": d.v501.isin([1, 2]).astype(float), "union_by18": ((d.v511 < 18) & d.v511.notna()).astype(float),
                      "birth_by20": ((d.v212 < 20) & d.v212.notna()).astype(float), "month": d.v006, "year": d.v007,
                      "region": d.region.map(lambda r: REGION_MAP.get(r, r))})
    pr = pd.read_stata(find(key, "PR"), columns=["hv001", "hv002", "hvidx", "hv121", "hv103", "hv104", "hv105", "hv005"], convert_categoricals=False)
    att = pr[["hv001", "hv002", "hvidx", "hv121"]].rename(columns={"hv001": "cluster", "hv002": "hh", "hvidx": "line"})
    n0 = len(d)
    d = d.merge(att, on=["cluster", "hh", "line"], how="left")
    assert len(d) == n0, "PR link must be one-to-one"
    d["attend"] = (d.hv121 == 2).astype(float).where(d.hv121.isin([0, 2]))
    d["neet"] = ((d.work12 == 0) & (d.attend == 0)).astype(float).where(d.work12.notna() & d.attend.notna() & d.age.between(15, 24))
    d["neet7"] = ((d.work7 == 0) & (d.attend == 0)).astype(float).where(d.work7.notna() & d.attend.notna() & d.age.between(15, 24))
    d["band"] = band(d.educ_years)
    d["band13"] = pd.cut(d.educ_years, [-1, 4, 8, 11, 12, 99], labels=["0-4", "5-8", "9-11", "12", "13+"]).astype(str).where(d.educ_years.notna())
    # pooled weights: rescale each sex to its de facto weighted count aged 15-29 in the household roster
    defacto = pr[(pr.hv103 == 1) & pr.hv105.between(15, 29)]
    pop = {sex: float((defacto.hv005[defacto.hv104 == code] / 1e6).sum()) for sex, code in ((1, 2), (0, 1))}
    for sex in (0, 1):
        m = (d.female == sex) & d.age.between(15, 29)
        d.loc[d.female == sex, "wp"] = d.loc[d.female == sex, "w"] * pop[sex] / d.loc[m, "w"].sum()
    link = {"pr_link_rate_15_24": float(d.loc[d.age.between(15, 24), "hv121"].notna().mean())}
    return d, link


def replicate(key, d):
    out = {}
    for sex, lab in ((1, "W"), (0, "M")):
        m = (d.female == sex) & d.age.between(15, 49) & (d.married_now == 1)
        x = d[m]
        val = 100 * float((x.w * x.work12.fillna(0)).sum() / x.w.sum())
        out[lab] = {"computed": round(val, 2), "published": PUBLISHED[(key, lab)], "diff": round(val - PUBLISHED[(key, lab)], 2)}
    return out


def svy(d, y, masks, wcol="w"):
    """Joint linearised estimates of domain means; returns (estimates, covariance)."""
    w = d[wcol].to_numpy(float); yv = d[y].to_numpy(float); ok = ~np.isnan(yv)
    est, Z = [], []
    for m in masks:
        mm = np.asarray(m) & ok
        W = w[mm].sum()
        if W <= 0:
            est.append(np.nan); Z.append(np.zeros(len(d))); continue
        yb = (w[mm] * yv[mm]).sum() / W
        z = np.zeros(len(d)); z[mm] = w[mm] * (yv[mm] - yb) / W
        est.append(yb); Z.append(z)
    Z = pd.DataFrame(np.column_stack(Z))
    g = Z.groupby([d.strata.to_numpy(), d.psu.to_numpy()]).sum()
    grand = g.to_numpy().mean(0)
    cov = np.zeros((len(masks), len(masks)))
    for _, gh in g.groupby(level=0):
        a = gh.to_numpy(); n = len(a)
        dv = a - (a.mean(0) if n > 1 else grand)
        cov += (n / (n - 1) if n > 1 else 1.0) * dv.T @ dv
    return np.array(est), cov


def test(est, se):
    z = est / se if se > 0 else np.nan
    return {"est_pp": 100 * est, "se_pp": 100 * se, "ci_pp": [100 * (est - 1.96 * se), 100 * (est + 1.96 * se)], "p": float(2 * stats.norm.sf(abs(z)))}


def holm(pv):
    ks = sorted(pv, key=pv.get); adj = {}; run = 0
    for i, k in enumerate(ks):
        run = max(run, min(1.0, (len(ks) - i) * pv[k])); adj[k] = run
    return adj


def cell_table(D, keys, y, sexes, ages, bands=None, bandcol="band", wcol="w", pooled=False):
    """est and cov per survey for domains (sex x band) at the given ages."""
    res = {}
    for k in keys:
        d = D[k]
        masks, names = [], []
        for sex in sexes:
            for b in ([None] + (bands or [])):
                m = d.age.between(*ages)
                if sex != "all":
                    m &= d.female == sex
                if b is not None:
                    m &= d[bandcol] == b
                masks.append(m.to_numpy()); names.append((sex, b))
        est, cov = svy(d, y, masks, wcol="wp" if pooled else wcol)
        res[k] = {"names": names, "est": est, "cov": cov}
    return res


def get(tab, k, name):
    i = tab[k]["names"].index(name)
    return tab[k]["est"][i], tab[k]["cov"][i, i], i


def change(tab, a, b, name):
    ea, va, _ = get(tab, a, name); eb, vb, _ = get(tab, b, name)
    return eb - ea, va + vb


def gradient_change(tab, a, b, sex, hi="12+", lo="0-4"):
    """(change at hi) - (change at lo): uses within-survey covariance of the two bands."""
    tot, var = 0.0, 0.0
    for k, sgn in ((b, 1), (a, -1)):
        _, _, ih = get(tab, k, (sex, hi)); _, _, il = get(tab, k, (sex, lo))
        e = tab[k]["est"]; c = tab[k]["cov"]
        tot += sgn * (e[ih] - e[il]); var += c[ih, ih] + c[il, il] - 2 * c[ih, il]
    return tot, var


def bootstrap_se(d, y, mask, B=300, seed=20261123):
    rng = np.random.default_rng(seed)
    out = []
    clusters = d[["strata", "psu"]].drop_duplicates()
    for _ in range(B):
        pick = clusters.groupby("strata", group_keys=False).apply(lambda g: g.sample(len(g), replace=True, random_state=int(rng.integers(1e9))))
        cnt = pick.groupby(["strata", "psu"]).size().rename("k").reset_index()
        dd = d.merge(cnt, on=["strata", "psu"])
        m = mask(dd)
        ww = dd.w * dd.k
        yy = dd[y]
        ok = m & yy.notna()
        out.append(float((ww[ok] * yy[ok]).sum() / ww[ok].sum()))
    return float(np.std(out, ddof=1))


def main():
    warnings.filterwarnings("ignore", category=UserWarning)
    warnings.filterwarnings("ignore", category=FutureWarning)  # pandas groupby.apply deprecation in the bootstrap (no effect on results)
    D, res = {}, {"prespecified_in_docstring": True, "replication_gate": {}, "linkage": {}}
    for k in SURVEYS:
        D[k], res["linkage"][k] = load(k)
        res["replication_gate"][k] = replicate(k, D[k])
    bad = {k: v for k, v in res["replication_gate"].items() if any(abs(x["diff"]) > 0.5 for x in v.values())}
    (OUT / "dhs_national_validation_2026_11_23.json").write_text(json.dumps(res, indent=1, default=float))
    print("replication gate:", json.dumps(res["replication_gate"]))
    print("linkage:", res["linkage"])
    assert not bad, f"REPLICATION GATE FAILED: {bad}"

    ET = ["ET2011", "ET2016", "ET2024"]
    # ---- primary: NEET 20-24, by sex and band
    tab = cell_table(D, ET, "neet", [1, 0], (20, 24), BANDS)
    tabp = cell_table(D, ET, "neet", ["all"], (20, 24), BANDS, pooled=True)
    lev = {k: {f"{'women' if s == 1 else 'men'}_{b or 'all'}": 100 * tab[k]["est"][i] for i, (s, b) in enumerate(tab[k]["names"])} for k in ET}
    for k in ET:
        lev[k].update({f"pooled_{b or 'all'}": 100 * tabp[k]["est"][i] for i, (s, b) in enumerate(tabp[k]["names"])})
    res["levels_NEET_20_24_pct"] = lev
    P, pv = {}, {}
    for s, lab in ((1, "women"), (0, "men")):
        e, v = change(tab, "ET2016", "ET2024", (s, None)); P[f"P1_{lab}"] = test(e, np.sqrt(v))
        e, v = gradient_change(tab, "ET2016", "ET2024", s); P[f"P3_{lab}"] = test(e, np.sqrt(v))
        e1, v1 = change(tab, "ET2016", "ET2024", (s, None)); e0, v0 = change(tab, "ET2011", "ET2016", (s, None))
        P[f"P4_{lab}"] = test(e1 - e0, np.sqrt(v1 + v0))
    e, v = change(tabp, "ET2016", "ET2024", ("all", None)); P["P1_pooled_descriptive"] = test(e, np.sqrt(v))
    res["primary"] = P
    res["primary_holm"] = holm({k: v["p"] for k, v in P.items() if not k.endswith("descriptive")})
    P2 = {}
    for s, lab in ((1, "women"), (0, "men")):
        for b in BANDS:
            e, v = change(tab, "ET2016", "ET2024", (s, b)); P2[f"{lab}_{b}"] = test(e, np.sqrt(v))
            e0, v0 = change(tab, "ET2011", "ET2016", (s, b)); P2[f"{lab}_{b}_pretrend_2011_2016"] = test(e0, np.sqrt(v0))
    res["P2_by_band"] = P2
    res["P2_holm_2016_2024"] = holm({k: v["p"] for k, v in P2.items() if "pretrend" not in k})
    # bootstrap check of the headline SEs
    res["bootstrap_check_P1_levels_se_pp"] = {}
    for k in ("ET2016", "ET2024"):
        for s, lab in ((1, "women"), (0, "men")):
            _, var, _ = get(tab, k, (s, None))
            bs = bootstrap_se(D[k], "neet", lambda z, s=s: (z.female == s) & z.age.between(20, 24))
            res["bootstrap_check_P1_levels_se_pp"][f"{k}_{lab}"] = {"linearised": 100 * np.sqrt(var), "bootstrap": 100 * bs}
    # ---- secondary
    shares = {}
    for k in ET:
        d = D[k]
        for s, lab in ((1, "women"), (0, "men")):
            m = (d.female == s) & d.age.between(20, 24) & d.band.notna()
            shares[f"{k}_{lab}"] = {b: float(100 * d.w[m & (d.band == b)].sum() / d.w[m].sum()) for b in BANDS}
    res["band_shares_20_24_pct"] = shares
    dec = {}
    for s, lab in ((1, "women"), (0, "men")):
        r16 = {b: get(tab, "ET2016", (s, b))[0] for b in BANDS}; r24 = {b: get(tab, "ET2024", (s, b))[0] for b in BANDS}
        s16 = {b: shares[f"ET2016_{lab}"][b] / 100 for b in BANDS}; s24 = {b: shares[f"ET2024_{lab}"][b] / 100 for b in BANDS}
        within = sum((s16[b] + s24[b]) / 2 * (r24[b] - r16[b]) for b in BANDS)
        comp = sum((s24[b] - s16[b]) * (r24[b] + r16[b]) / 2 for b in BANDS)
        dec[lab] = {"within_band_pp": 100 * within, "composition_pp": 100 * comp}
    res["decomposition_2016_2024"] = dec
    work = {}
    for ages in ((20, 24), (25, 29)):
        t = cell_table(D, ET, "work12", [1, 0], ages, BANDS)
        for s, lab in ((1, "women"), (0, "men")):
            for b in [None] + BANDS:
                e, v = change(t, "ET2016", "ET2024", (s, b))
                work[f"{ages[0]}_{ages[1]}_{lab}_{b or 'all'}"] = {"levels_pct": [100 * get(t, k, (s, b))[0] for k in ET], **test(e, np.sqrt(v))}
    res["S_work12_change_2016_2024"] = work
    fam = {}
    for y in ("married_now", "union_by18", "birth_by20"):
        t = cell_table(D, ET, y, [1], (20, 24))
        fam[y] = {"levels_pct": [100 * get(t, k, (1, None))[0] for k in ET],
                  "change_2016_2024": test(*[(lambda e, v: (e, np.sqrt(v)))(*change(t, "ET2016", "ET2024", (1, None)))][0]),
                  "change_2011_2016": test(*[(lambda e, v: (e, np.sqrt(v)))(*change(t, "ET2011", "ET2016", (1, None)))][0])}
    res["S_family_women_20_24"] = fam
    NG = ["NG2018", "NG2024", "NG2025"]
    tn = cell_table(D, NG, "neet", [1, 0], (20, 24), BANDS); tw = cell_table(D, NG, "work12", [1, 0], (20, 24), BANDS)
    ng = {}
    for s, lab in ((1, "women"), (0, "men")):
        for b in [None] + BANDS:
            en, vn = change(tn, "NG2018", "NG2024", (s, b)); ew, vw = change(tw, "NG2018", "NG2024", (s, b))
            ng[f"{lab}_{b or 'all'}"] = {"NEET_levels_pct_2018_2024_2025interim": [100 * get(tn, k, (s, b))[0] for k in NG], "NEET_change": test(en, np.sqrt(vn)),
                                        "work12_levels_pct_2018_2024_2025interim": [100 * get(tw, k, (s, b))[0] for k in NG], "work12_change": test(ew, np.sqrt(vw))}
    res["S_nigeria_20_24"] = ng
    cf = {}
    for s, lab in ((1, "women"), (0, "men")):
        ch = {}
        for grp, inset in (("conflict", True), ("other", False)):
            sub = {k: D[k][D[k].region.isin(CONFLICT) == inset] for k in ("ET2016", "ET2024")}
            t = cell_table(sub, ["ET2016", "ET2024"], "neet", [s], (20, 24))
            ch[grp] = change(t, "ET2016", "ET2024", (s, None))
        cf[lab] = {"conflict_change": test(ch["conflict"][0], np.sqrt(ch["conflict"][1])), "other_change": test(ch["other"][0], np.sqrt(ch["other"][1])),
                   "difference": test(ch["conflict"][0] - ch["other"][0], np.sqrt(ch["conflict"][1] + ch["other"][1]))}
    res["S_conflict_regions"] = cf
    # ---- robustness of P1 (both sexes)
    rob = {}
    def p1(Dx, y="neet", ages=(20, 24), wcol="w"):
        o = {}
        t = cell_table(Dx, ["ET2016", "ET2024"], y, [1, 0], ages, wcol=wcol)
        for s, lab in ((1, "women"), (0, "men")):
            e, v = change(t, "ET2016", "ET2024", (s, None)); o[lab] = test(e, np.sqrt(v))
        return o
    rob["ages_21_23"] = p1(D, ages=(21, 23))
    rob["ages_15_24"] = p1(D, ages=(15, 24))
    rob["usual_residents"] = p1({k: D[k][D[k].usual == 1] for k in ("ET2016", "ET2024")})
    rob["exclude_JulAug_2024"] = p1({"ET2016": D["ET2016"], "ET2024": D["ET2024"][~((D["ET2024"].year == 2024) & D["ET2024"].month.isin([7, 8]))]})
    # post hoc (24 Nov 2026, #86): the window compared in Appendix D is July-September, so drop the same window
    rob["exclude_JulSep_2024_posthoc"] = p1({"ET2016": D["ET2016"], "ET2024": D["ET2024"][~((D["ET2024"].year == 2024) & D["ET2024"].month.isin([7, 8, 9]))]})
    unw = {k: D[k].assign(w=1.0) for k in ("ET2016", "ET2024")}
    rob["unweighted"] = p1(unw)
    rob["neet_with_current_work"] = p1(D, y="neet7")
    rw = D["ET2024"].copy()
    for s in (0, 1):
        a = D["ET2016"][(D["ET2016"].female == s) & D["ET2016"].age.between(20, 24)]; b = rw[(rw.female == s) & rw.age.between(20, 24)]
        sa = a.groupby(["region", "urban"]).w.sum() / a.w.sum(); sb = b.groupby(["region", "urban"]).w.sum() / b.w.sum()
        f = (sa / sb).rename("f").reset_index()
        idx = (rw.female == s)
        rw.loc[idx, "w"] = rw.loc[idx, "w"] * rw.loc[idx, ["region", "urban"]].merge(f, on=["region", "urban"], how="left").f.fillna(1.0).to_numpy()
    rob["reweighted_2024_to_2016_region_urban"] = p1({"ET2016": D["ET2016"], "ET2024": rw})
    lv = {}
    for s, lab in ((1, "women"), (0, "men")):
        t = cell_table(D, ["ET2016", "ET2024"], "neet", [s], (20, 24), [0, 1, 2, 3], bandcol="educ_level")
        lv[lab] = {["none", "primary", "secondary", "higher"][b]: test(*(lambda e, v: (e, np.sqrt(v)))(*change(t, "ET2016", "ET2024", (s, b)))) for b in range(4)}
    rob["by_v106_level"] = lv
    res["robustness_P1"] = rob
    d24 = D["ET2024"][D["ET2024"].age.between(20, 24) & (D["ET2024"].year.isin([2024, 2025]))].copy()
    d24["window"] = np.where((d24.year == 2024) & d24.month.isin([7, 8, 9]), "Jul-Sep", "Oct-Mar")
    res["season_check_ET2024_20_24"] = {f"{lab}_{wnd}": {"work7_pct": float(100 * np.average(g.work7.dropna(), weights=g.w[g.work7.notna()])),
                                                         "work12_pct": float(100 * np.average(g.work12.dropna(), weights=g.w[g.work12.notna()])), "n": int(len(g))}
                                        for (s, wnd), g in d24.groupby(["female", "window"]) for lab in [("women" if s == 1 else "men")]}
    (OUT / "dhs_national_validation_2026_11_23.json").write_text(json.dumps(res, indent=1, default=float))
    print("written")


if __name__ == "__main__":
    main()
