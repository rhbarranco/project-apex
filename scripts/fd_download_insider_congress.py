"""Download insider open-market purchases (S&P 500) and House congressional purchases from
Financial Datasets, within a hard request budget. Run on your own Mac:

    cd ~/Desktop/"Project Apex"
    read -s FD_API_KEY && export FD_API_KEY      # paste your key, press Enter (nothing shows)
    python3 scripts/fd_download_insider_congress.py

Your key stays in this Terminal window only; it is never written to disk or shared.
Stops at MAX_REQUESTS billable requests or on any payment error (HTTP 402). Safe to re-run:
tickers already downloaded are skipped. Output: data/incoming/fd/ (summary in fd_manifest.json).
"""
import csv
import glob
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

MAX_REQUESTS = int(os.environ.get("FD_MAX_REQUESTS", "1700"))  # cumulative; first run used 800 (~$8.66)
BASE = "https://api.financialdatasets.ai"
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "incoming" / "fd"
OUT.mkdir(parents=True, exist_ok=True)
KEY = os.environ.get("FD_API_KEY")
if not KEY:
    sys.exit("Set FD_API_KEY first (see the instructions at the top of this file).")

state_path = OUT / "fd_manifest.json"
state = json.loads(state_path.read_text()) if state_path.exists() else {"requests": 0, "done": [], "errors": {}}


def save():
    state_path.write_text(json.dumps(state, indent=1))


def get(url, billable=True):
    if billable and state["requests"] >= MAX_REQUESTS:
        raise SystemExit(f"Budget cap reached ({MAX_REQUESTS} requests). Stopping.")
    req = urllib.request.Request(url, headers={"X-API-KEY": KEY})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                if billable:
                    state["requests"] += 1
                return json.loads(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 402:
                save(); raise SystemExit("HTTP 402: credits exhausted. Stopping.")
            if e.code == 429:
                time.sleep(5 * (attempt + 1)); continue
            raise
    raise RuntimeError("rate-limited repeatedly")


def paged(url):
    rows, key = [], None
    while url:
        d = get(url)
        key = key or next((k for k, v in d.items() if isinstance(v, list)), None)
        rows += d.get(key, []) if key else []
        url = d.get("next_page_url")
    return rows


# 1) which transaction types count as open-market purchases (free helper endpoint)
types = get(f"{BASE}/insider-trades/transaction-types/", billable=False)
types = types if isinstance(types, list) else next((v for v in types.values() if isinstance(v, list)), [])
buy_types = [t for t in types if "purchase" in str(t).lower()]
print("purchase transaction types:", buy_types)
if not buy_types:
    sys.exit("No purchase transaction type found; send Claude the list printed above.")

# 2) tickers: current S&P 500 constituents saved in the project
f = sorted(glob.glob(str(ROOT / "data" / "raw" / "sp500_constituents_current" / "*.csv")))[-1]
tickers = [r["Symbol"].strip() for r in csv.DictReader(open(f))]
print(f"{len(tickers)} tickers; requests used so far: {state['requests']}")

# 2b) House congressional purchases, one window per year
pol_path = OUT / "house_purchases.jsonl"
if not state.get("politicians_done"):
    with pol_path.open("w") as out:
        for y in range(2012, 2027):
            q = urllib.parse.urlencode({"chamber": "house", "transaction_type": "purchase", "limit": 5000,
                                        "filing_date_gte": f"{y}-01-01", "filing_date_lte": f"{y}-12-31"})
            rows = paged(f"{BASE}/politician-trades?{q}")
            for r in rows:
                out.write(json.dumps(r) + "\n")
            print(f"  House purchases {y}: {len(rows)}")
    state["politicians_done"] = True
    save()


ins_path = OUT / "insider_purchases.jsonl"
with ins_path.open("a") as out:
    for i, t in enumerate(tickers):
        if t in state["done"]:
            continue
        api_t = t.replace(".", "-")
        try:
            rows = []
            for bt in buy_types:
                q = urllib.parse.urlencode({"ticker": api_t, "transaction_type": bt,
                                            "filing_date_gte": "2009-06-01", "limit": 5000})
                rows += paged(f"{BASE}/insider-trades?{q}")
            for r in rows:
                out.write(json.dumps(r) + "\n")
            state["done"].append(t)
        except SystemExit:
            save(); raise
        except Exception as e:
            state["errors"][t] = str(e)[:200]
        if i % 25 == 0:
            save(); print(f"  {i}/{len(tickers)} tickers, {state['requests']} requests used")
save()

print(f"\nDone. Billable requests used: {state['requests']} of the {MAX_REQUESTS} cap. "
      f"Tickers done: {len(state['done'])}; errors: {len(state['errors'])}.")
