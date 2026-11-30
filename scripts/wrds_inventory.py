"""WRDS inventory: lists which libraries this account can see and the columns of the key
tables. Downloads NO data. Run on your own Mac; you type your WRDS login when prompted
(approve the Duo push). Output: data/incoming/wrds/inventory.txt

    cd ~/Desktop/"Project Apex"
    python3 -m pip install --user wrds
    python3 scripts/wrds_inventory.py
"""
from pathlib import Path

import wrds

OUT = Path(__file__).resolve().parents[1] / "data" / "incoming" / "wrds" / "inventory.txt"
WANT = {"crsp": ["msf", "msf_v2", "msenames", "msedelist", "stksecurityinfohist"],
        "comp": ["funda", "fundq"],
        "crsp_a_ccm": ["ccmxpf_lnkhist"],
        "ff": ["factors_monthly"]}

db = wrds.Connection()
libs = sorted(db.list_libraries())
lines = [f"Libraries visible to this account ({len(libs)}):", ", ".join(libs), ""]
for lib, tables in WANT.items():
    if lib not in libs:
        lines.append(f"[{lib}] NOT AVAILABLE"); continue
    have = set(db.list_tables(library=lib))
    for t in tables:
        if t not in have:
            lines.append(f"[{lib}.{t}] not found"); continue
        try:
            d = db.describe_table(library=lib, table=t)
            lines.append(f"[{lib}.{t}] columns: " + ", ".join(d["name"].astype(str)))
        except Exception as e:  # permission or schema issues are reported, not hidden
            lines.append(f"[{lib}.{t}] could not describe: {e}")
# Table names (metadata only, no data) for libraries relevant to planned studies.
KEYWORDS = ["crsp", "comp", "ciq", "audit", "board", "fjc", "judic", "tr_", "ibes", "sec",
            "ff", "spdj", "wrdsapps", "patent", "contrib"]
lines.append("")
for lib in libs:
    if any(k in lib.lower() for k in KEYWORDS):
        try:
            tabs = sorted(db.list_tables(library=lib))
            lines.append(f"<{lib}> {len(tabs)} tables: " + ", ".join(tabs[:200]))
        except Exception as e:
            lines.append(f"<{lib}> not accessible: {e}")
db.close()
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text("\n".join(lines) + "\n")
print(f"Wrote {OUT}")
