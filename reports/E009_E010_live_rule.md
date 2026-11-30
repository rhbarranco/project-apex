# E009 / E010 — live rule check and whipsaw buffers (SPY, 2000-12 to 2026-11)

**E009:** PASS. **E010:** ADOPT B2_band2.

| strategy | start | end | cagr | vol_ann | sharpe_ann | sortino_ann | max_drawdown |
|---|---|---|---|---|---|---|---|
| B0_live | 2000-12-01 | 2026-11-01 | 0.079 | 0.098 | 0.828 | 0.729 | -0.232 |
| B1_band1 | 2000-12-01 | 2026-11-01 | 0.095 | 0.094 | 1.013 | 0.907 | -0.127 |
| B2_band2 | 2000-12-01 | 2026-11-01 | 0.084 | 0.103 | 0.840 | 0.687 | -0.196 |
| H_half | 2000-12-01 | 2026-11-01 | 0.079 | 0.092 | 0.870 | 0.813 | -0.141 |
| TESTED_E001_construction | 2000-12-01 | 2026-11-01 | 0.080 | 0.104 | 0.793 | 0.697 | -0.196 |
| buy_hold | 2000-12-01 | 2026-11-01 | 0.087 | 0.150 | 0.635 | 0.572 | -0.508 |

| strategy | switches/yr | avg weight | Sharpe if cash earns 10y yield | CAGR if cash earns 10y yield |
|---|---|---|---|---|
| B0_live | 1.5 | 0.73 | 0.933 | 8.957% |
| B1_band1 | 0.88 | 0.74 | 1.121 | 10.522% |
| B2_band2 | 0.73 | 0.74 | 0.936 | 9.405% |
| H_half | 2.77 | 0.71 | 0.991 | 8.999% |
| TESTED_E001_construction | 1.12 | 0.72 | 0.895 | 9.114% |
| buy_hold | 0.0 | 1.00 | 0.635 | 8.719% |

Sharpe diff live vs buy-hold: +0.194 [-0.175, +0.560]. Live vs tested construction: +0.035 [-0.216, +0.252].

A7: up-month base rate (SPY month-end closes, 2000-02 to 2026-10): 60.7% (n=321).
