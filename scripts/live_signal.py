"""Live signal engine (standard library only, so it runs anywhere python3 exists).

Inputs:  data/live/spy_daily.csv  (date,close; SPY daily closes, split-adjusted)
Usage:
  python3 scripts/live_signal.py status [--vix 23.8]          # print signal JSON
  python3 scripts/live_signal.py log --vix 23.8 [--final]     # log snapshot (+ month-end stance if --final)
  python3 scripts/live_signal.py predict --vix 23.8           # log next-month predictions (once per month)
  python3 scripts/live_signal.py score                        # score predictions whose window has ended

Model portfolio (tested rule E001, Faber 2007, month-end-close version):
  at each month-end close, hold the S&P 500 index fund if SPY >= its 10-month average of
  month-end closes; otherwise hold a money market / short-term Treasury fund for the next month.
Differences from the backtest: E001 used monthly-average index prices with a one-month skip;
live uses month-end closes and acts at the next open. Reported, not hidden.
"""
import csv
import json
import math
import sys
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from apex import ledger  # noqa: E402  (stdlib only)

PRICES = ROOT / "data" / "live" / "spy_daily.csv"
BASE_RATE_UP_MONTH = None  # filled from registry/constants.json if present


def load():
    rows = []
    with PRICES.open() as f:
        for r in csv.DictReader(f):
            rows.append((date.fromisoformat(r["date"]), float(r["close"])))
    rows.sort()
    return rows


def month_ends(rows):
    me = {}
    for d, c in rows:
        me[(d.year, d.month)] = (d, c)  # last trading day seen in each month
    return [me[k] for k in sorted(me)]


def is_month_complete(d: date, rows) -> bool:
    """True if d is the last trading day of its month among data we have, judged by calendar:
    the next weekday is in a new month (holidays may make this conservative)."""
    from datetime import timedelta
    n = d + timedelta(days=1)
    while n.weekday() >= 5:
        n += timedelta(days=1)
    return n.month != d.month


RULE_V2_EFFECTIVE = date(2026, 12, 31)   # E010: 2% buffer band (state machine)
BAND = 0.02
STOCKS = "STOCKS (S&P 500 index fund)"
SAFE = "SAFE (money market / short-term Treasury fund)"


def stance_v2(close, sma, prior):
    """2% band: leave stocks only below sma*(1-BAND); re-enter only above sma*(1+BAND)."""
    if prior == STOCKS and close < sma * (1 - BAND):
        return SAFE
    if prior == SAFE and close > sma * (1 + BAND):
        return STOCKS
    return prior


def prior_stance():
    d = [r for r in ledger.read("model_portfolio") if r.get("type") == "month_end_decision"]
    return d[-1]["stance_next_month"] if d else None


def signal(rows, vix=None):
    me = month_ends(rows)
    last_d, last_c = rows[-1]
    closes = [c for _, c in me[-10:]]
    if len(closes) < 10:
        raise SystemExit("Need at least 10 months of SPY closes in data/live/spy_daily.csv")
    sma10 = sum(closes) / 10
    window = [c for d, c in rows if (last_d - d).days <= 365]
    high = max(window)
    prev_c = rows[-2][1]
    rets = [rows[i][1] / rows[i - 1][1] - 1 for i in range(max(1, len(rows) - 21), len(rows))]
    rv21 = (sum(r * r for r in rets) / len(rets)) ** 0.5 * math.sqrt(252)
    stance_v1 = STOCKS if last_c >= sma10 else SAFE
    prior = prior_stance()
    use_v2 = last_d >= RULE_V2_EFFECTIVE and prior is not None
    stance = stance_v2(last_c, sma10, prior) if use_v2 else stance_v1
    return {
        "as_of": last_d.isoformat(),
        "spy_close": round(last_c, 2),
        "sma10_month_end": round(sma10, 2),
        "pct_vs_sma10": round((last_c / sma10 - 1) * 100, 2),
        "trend_stance_if_month_ended_now": stance,
        "rule_version": "v2 (2% band)" if use_v2 else "v1 (no band)",
        "prior_stance": prior,
        "v2_exit_level": round(sma10 * (1 - BAND), 2),
        "v2_reentry_level": round(sma10 * (1 + BAND), 2),
        "is_month_end_session": is_month_complete(last_d, rows),
        "drawdown_from_52w_high_pct": round((last_c / high - 1) * 100, 2),
        "day_change_pct": round((last_c / prev_c - 1) * 100, 2),
        "realized_vol_21d_ann_pct": round(rv21 * 100, 1),
        "vix": vix,
        "alerts": alerts(last_c, sma10, prev_c, high, vix),
    }


def alerts(c, sma, prev, high, vix):
    a = []
    if abs(c / sma - 1) < 0.02:
        a.append("Within 2% of the 10-month trend line: the month-end decision could flip.")
    if c / prev - 1 <= -0.03:
        a.append("S&P 500 fell 3% or more today.")
    if vix is not None and vix >= 30:
        a.append(f"VIX at {vix}: high-stress market.")
    if c / high - 1 <= -0.10:
        a.append("S&P 500 is in a correction (10%+ below its 52-week high).")
    return a


def cmd_log(rows, vix, final):
    s = signal(rows, vix)
    ledger.append("signals", {"type": "daily_snapshot", **s})
    if final:
        if not s["is_month_end_session"]:
            raise SystemExit("--final used on a day that is not the last trading day of the month")
        ledger.append("model_portfolio", {"type": "month_end_decision", "as_of": s["as_of"],
                                          "stance_next_month": s["trend_stance_if_month_ended_now"],
                                          "spy_close": s["spy_close"], "sma10": s["sma10_month_end"],
                                          "rule": "E001 SMA10, month-end close"})
    print(json.dumps(s, indent=2))


def cmd_predict(rows, vix):
    s = signal(rows, vix)
    month = s["as_of"][:7]
    done = [p for p in ledger.read("predictions") if p.get("issued_month") == month]
    if done:
        print(f"Predictions for {month} already logged; not duplicating."); return
    consts = json.loads((ROOT / "registry" / "constants.json").read_text())
    preds = [
        {"id": f"{month}-up", "issued_month": month, "issued_as_of": s["as_of"], "model": "climatology baseline",
         "question": "Will SPY's next calendar month close above this month's last close?",
         "probability_up": consts["base_rate_up_month"], "start_close": s["spy_close"],
         "score": "Brier", "status": "open"},
    ]
    if vix is not None:
        preds.append({"id": f"{month}-vol", "issued_month": month, "issued_as_of": s["as_of"],
                      "model": "VIX as forecast of next-month realized volatility",
                      "question": "Annualized realized volatility of SPY daily returns over the next calendar month",
                      "forecast_vol_ann_pct": vix, "score": "absolute error (pct points)", "status": "open"})
    for p in preds:
        ledger.append("predictions", p)
    print(json.dumps(preds, indent=2))


def cmd_score(rows):
    me = {(d.year, d.month): (d, c) for d, c in rows}
    scored = {p["prediction_id"] for p in ledger.read("prediction_scores")}
    out = []
    for p in ledger.read("predictions"):
        if p["id"] in scored:
            continue
        y, m = map(int, p["issued_month"].split("-"))
        ny, nm = (y + 1, 1) if m == 12 else (y, m + 1)
        nny, nnm = (ny + 1, 1) if nm == 12 else (ny, nm + 1)
        if not any(d.year == nny and d.month == nnm for d, _ in rows):
            continue  # next month not complete yet
        end_c = me[(ny, nm)][1]
        if p["id"].endswith("-up"):
            outcome = 1.0 if end_c > p["start_close"] else 0.0
            res = {"outcome_up": outcome, "brier": round((p["probability_up"] - outcome) ** 2, 4)}
        else:
            r = [(d, c) for d, c in rows if (d.year, d.month) in [(y, m), (ny, nm)]]
            rets = [r[i][1] / r[i - 1][1] - 1 for i in range(1, len(r)) if (r[i][0].year, r[i][0].month) == (ny, nm)]
            rv = (sum(x * x for x in rets) / len(rets)) ** 0.5 * math.sqrt(252) * 100
            res = {"realized_vol_ann_pct": round(rv, 2), "abs_error": round(abs(rv - p["forecast_vol_ann_pct"]), 2)}
        rec = {"prediction_id": p["id"], **res}
        ledger.append("prediction_scores", rec)
        out.append(rec)
    print(json.dumps(out, indent=2) if out else "Nothing new to score.")


if __name__ == "__main__":
    args = sys.argv[1:]
    vix = float(args[args.index("--vix") + 1]) if "--vix" in args else None
    rows = load()
    cmd = args[0] if args else "status"
    if cmd == "status":
        print(json.dumps(signal(rows, vix), indent=2))
    elif cmd == "log":
        cmd_log(rows, vix, "--final" in args)
    elif cmd == "predict":
        cmd_predict(rows, vix)
    elif cmd == "score":
        cmd_score(rows)
