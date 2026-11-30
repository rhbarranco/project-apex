# Data Acquisition Registry

Status: **IN HAND** (vintaged in `data/raw/`), **CONNECTOR** (available via chat tools), **CANDIDATE** (not acquired).
Hashes of every stored file are in `registry/data_manifest.jsonl`.

| Source | Coverage | Status | Cost | Reliability / caveats | Predictive role |
|---|---|---|---|---|---|
| Shiller S&P composite (GitHub mirror) | 1871-01 → fundamentals 2023-06; price → 2026-09 | IN HAND | Free | Prices are monthly averages (see E000). Pre-1926 earnings/dividends interpolated from annual data. Post-2023-06 rows are FRED prices, unverified construction. | Long-history index returns, valuation |
| US 10-yr Treasury yield (FRED via GitHub) | 1953-04 → 2026-09 | IN HAND | Free | Official | Rates, term structure |
| CPI-U (BLS via GitHub) | 1913 → 2026-09 | IN HAND | Free | Official; revisions minor for CPI-U | Inflation regime, real returns |
| VIX daily (CBOE via GitHub) | 1990-01 → 2026-11 | IN HAND | Free | Verify license for commercial use | Volatility regime |
| S&P 500 current constituents | Current only | IN HAND | Free | **Survivorship-biased. Never use for history.** | Universe reference only |
| Financial Datasets | Fundamentals, filings, insider, 13F, macro, prices | CONNECTOR (unfunded) | Pay per request | Check point-in-time handling and delisted coverage before use | Stock-level features |
| Bigdata.com | News, sentiment, events, tearsheets | CONNECTOR | Per account | Text is timestamped; verify for look-ahead | Sentiment, events |
| Shiller `ie_data.xls` (current) | 1871 → present | CANDIDATE (user download) | Free | Same as above, current | Refresh fundamentals |
| FRED (T-bill, credit spreads, macro) | Varies, 1919+ | CANDIDATE | Free | Use ALFRED vintages for true point-in-time macro | Macro, cash returns |
| Ken French data library | 1926+ factors | CANDIDATE | Free | Academic standard | Factor benchmarks |
| CRSP + Compustat (WRDS) | 1926+ / 1950+ incl. delisted | CANDIDATE (check Ole Miss access) | Institutional | Gold standard; survivorship-free | Cross-sectional research |
| SEC EDGAR full-text / XBRL | 1993+ / 2009+ | CANDIDATE | Free | Filing timestamps give true availability dates | Fundamentals, text, fraud signals |
| Goyal-Welch predictor dataset | 1871+ | CANDIDATE | Free | Standard equity-premium predictor set | Benchmark for return prediction |

Rule: never fabricate missing data. Missing is NaN, and every report states its coverage.
