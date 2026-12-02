# Code run in the Bigdata.com sandbox for E011 (bigdata_computer). Requires `client` from bigdata_data.
# ids: XLB 3A0K9H, XLE 9H6YKE, XLF C86CD7, XLI EII7TL, XLK B1E90E, XLP M7C2BC, XLU 660FF7, XLV 60CSAR, XLY 83UOE7, SPY 672082
# 1) daily closes per id for 2000-01-01..2009-12-31 and 2010-01-01..2026-11-30 (5000-row cap per call); dividends via client.price.dividends(limit=1000)
# 2) tr = ((px + div) / px.shift(1)).fillna(1).cumprod(); wk = tr.resample("W-FRI").last().loc[:"2026-11-27"]
# 3) signals: S1 W.shift(4)/W.shift(52)-1; S2 W/W.shift(4)-1; S3 -(W/W.shift(1)-1); S4 W/W.shift(26)-1;
#    S5 -R.rolling(26).std(); S6 P/P.rolling(52).max() (P = weekly price closes)
# 4) top-3 equal weight by signal at week t, held week t+1; cost 5 bps x turnover; excess vs equal-weight nine
# 5) Newey-West t (lag 4), one-sided p; Holm across six signals on validation 2013-2019
