"""DHS ingestion (ANALYSIS_LOG #70): extract only the needed recodes from the downloaded bundles.

Licensed data (DHS terms of use): kept under data_raw/restricted/ (git-ignored); never committed,
shared or redistributed; aggregates only leave this folder.
Per bundle, extracts the IR (women), MR (men), PR (household members), HR (household) folders, the GPS
cluster folder (GE) and the DHS geospatial covariates (GC), when present. Rejects absolute or parent-
directory member paths. Writes INGEST_MANIFEST.json with the zip hash and each extracted file's hash
and size. Re-running overwrites the extraction from the same zips (deterministic).
Also writes a structural summary (no outcome variables): rows per file, interview year-months, and
clusters by region, to check coverage (for example Tigray in 2024-25) before the analysis plan.
"""
import hashlib
import json
import re
import zipfile
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "data_raw/restricted/dhs"
ZIPS = BASE / "zips"
OUT = BASE / "extracted"
WANT = re.compile(r"^(..)(IR|MR|PR|HR)..DT/|^(..)(GE|GC)..FL/", re.I)


def sha(p, n=None):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def survey_key(zname):
    m = re.match(r"^([A-Z]{2})_(\d{4}(?:-\d{2})?)_(DHS|INTERIMDHS)_", zname)
    assert m, f"unexpected zip name {zname}"
    return f"{m.group(1)}_{m.group(2)}_{m.group(3)}"


def main():
    manifest = {"note": "DHS microdata, licensed to the registered project; do not share or redistribute", "surveys": {}}
    for z in sorted(ZIPS.glob("*.zip")):
        key = survey_key(z.name)
        dest = OUT / key
        dest.mkdir(parents=True, exist_ok=True)
        entry = {"zip": z.name, "zip_sha256": sha(z), "zip_bytes": z.stat().st_size, "files": {}}
        with zipfile.ZipFile(z) as zf:
            for info in zf.infolist():
                name = info.filename.replace("\\", "/")
                parts = name.split("/")
                assert not name.startswith("/") and ".." not in parts and ":" not in parts[0], f"unsafe member path {name}"
                if info.is_dir() or not WANT.match(name):
                    continue
                target = dest / name
                target.parent.mkdir(parents=True, exist_ok=True)
                with zf.open(info) as src, open(target, "wb") as dst:
                    dst.write(src.read())
                entry["files"][name] = {"bytes": target.stat().st_size, "sha256_16": sha(target)[:16]}
        manifest["surveys"][key] = entry
        print(key, len(entry["files"]), "files extracted")
    (BASE / "INGEST_MANIFEST.json").write_text(json.dumps(manifest, indent=1))
    # structural summary (no outcomes)
    summ = {}
    for key in manifest["surveys"]:
        d = OUT / key
        s = {}
        for rec, region, cluster, yr, mo in (("IR", "v024", "v001", "v007", "v006"), ("MR", "mv024", "mv001", "mv007", "mv006"),
                                             ("PR", "hv024", "hv001", "hv007", "hv006"), ("HR", "hv024", "hv001", "hv007", "hv006")):
            f = [p for p in d.rglob("*.dta") if re.search(rf"{rec}..FL\.dta$", p.name, re.I)]
            if not f:
                s[rec] = "missing"; continue
            df = pd.read_stata(f[0], columns=[region, cluster, yr, mo], convert_categoricals=True)
            s[rec] = {"file": f[0].name, "rows": int(len(df)),
                      "interview_year_month": {f"{int(y)}-{int(m):02d}": int(n) for (y, m), n in df.groupby([yr, mo], observed=True).size().items()},
                      "clusters_by_region": {str(r): int(n) for r, n in df.groupby(region, observed=True)[cluster].nunique().items()}}
        summ[key] = s
    (BASE / "STRUCTURE_SUMMARY.json").write_text(json.dumps(summ, indent=1))
    print("manifest and structure summary written")


if __name__ == "__main__":
    main()
