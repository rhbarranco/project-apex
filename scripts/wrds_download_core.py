"""Download the core WRDS datasets for Project Apex Phase 2. Run on your own Mac:

    cd ~/Desktop/"Project Apex"
    python3 scripts/wrds_download_core.py

LICENSE: WRDS data is for academic, non-commercial research only. Files are written to
~/ApexWRDS/, OUTSIDE the Project Apex folder, so the AI assistant connected to that folder
cannot access them (WRDS AI policy) and only you can (WRDS Data Download and Analysis Policy).
Analysis scripts run on this Mac and write aggregate results only. Delete ~/ApexWRDS when you
no longer need it or when your Ole Miss affiliation ends.

Expected: 10-40 minutes, roughly 0.5-1.5 GB. Safe to re-run: finished files are skipped.
"""
import gzip
import hashlib
import json
import time
from datetime import datetime, timezone
from pathlib import Path

import wrds

OUT = Path.home() / "ApexWRDS"
OUT.mkdir(parents=True, exist_ok=True)

MSF_COLS = "permno, permco, date, ret, retx, prc, shrout, vol, cfacpr, cfacshr, hexcd, hsiccd"
FUNDA_COLS = ("gvkey, datadate, fyear, fyr, sich, at, lt, ceq, seq, pstk, pstkl, pstkrv, txditc, "
              "sale, revt, cogs, xsga, xrd, oibdp, oiadp, ib, ni, dp, capx, che, act, lct, dlc, "
              "dltt, invt, rect, ap, csho, prcc_f, dvc, oancf, re, wcap, ebit, xint, txt")

JOBS = [
    # name, SQL, chunk by decade on this date column (or None)
    ("crsp_msf", f"select {MSF_COLS} from crsp.msf where date between '{{a}}' and '{{b}}'", "date"),
    ("crsp_msenames", "select permno, permco, namedt, nameendt, shrcd, exchcd, siccd, ticker, comnam "
                      "from crsp.msenames", None),
    ("crsp_msedelist", "select permno, dlstdt, dlstcd, dlret, dlretx, dlprc from crsp.msedelist", None),
    ("ccm_link", "select gvkey, lpermno as permno, lpermco as permco, linktype, linkprim, linkdt, linkenddt "
                 "from crsp.ccmxpf_lnkhist where linktype in ('LU','LC') and linkprim in ('P','C')", None),
    ("comp_funda", f"select {FUNDA_COLS} from comp.funda where indfmt='INDL' and datafmt='STD' "
                   "and popsrc='D' and consol='C'", None),
    ("ff_factors_monthly", "select * from ff.factors_monthly", None),
    ("ff_fivefactors_monthly", "select * from ff.fivefactors_monthly", None),
    ("lit_firmyear", "select * from contrib_corp_fed_litigation.firmyear_level", None),
    ("lit_lawsuit", "select * from contrib_corp_fed_litigation.lawsuit_level", None),
]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def main():
    db = wrds.Connection()
    manifest_path = OUT / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {}
    for name, sql, chunk_col in JOBS:
        path = OUT / f"{name}.csv.gz"
        if name in manifest and path.exists():
            print(f"skip {name} (already downloaded)")
            continue
        t0, rows = time.time(), 0
        try:
            with gzip.open(path, "wt") as f:
                if chunk_col:
                    first = True
                    for start in range(1920, 2040, 10):
                        df = db.raw_sql(sql.format(a=f"{start}-01-01", b=f"{start + 9}-12-31"))
                        if len(df):
                            df.to_csv(f, index=False, header=first)
                            first, rows = False, rows + len(df)
                        print(f"  {name} {start}s: {len(df):,} rows")
                else:
                    df = db.raw_sql(sql)
                    df.to_csv(f, index=False)
                    rows = len(df)
            manifest[name] = {"file": path.name, "rows": rows, "sha256": sha256(path),
                              "downloaded_utc": datetime.now(timezone.utc).isoformat(),
                              "seconds": round(time.time() - t0), "license": "WRDS academic non-commercial"}
            manifest_path.write_text(json.dumps(manifest, indent=2))
            print(f"OK   {name}: {rows:,} rows in {time.time() - t0:.0f}s")
        except Exception as e:  # report and continue with the next dataset
            path.unlink(missing_ok=True)
            print(f"FAIL {name}: {type(e).__name__}: {e}")
    db.close()
    print(f"\nDone. Manifest: {manifest_path}")


if __name__ == "__main__":
    main()
