# Multiple-testing audit (holdout 1990–2023)

Trials counted: 8. Note: the true number of trials is larger, because the published rules tested here were themselves selected from many variants by their authors, and the language model building this system already knows how these strategies performed historically.

| strategy | Sharpe (ann.) | PSR vs 0 | Deflated SR | P(SR > buy-and-hold SR) |
|---|---|---|---|---|
| E001 | 0.952 | 1.000 | 1.000 | 0.702 |
| E002 | 0.965 | 1.000 | 1.000 | 0.726 |
| E004a_logit | 0.738 | 1.000 | 0.993 | 0.315 |
| E004b_gbm | 0.636 | 0.999 | 0.978 | 0.153 |
| buy_hold | 0.838 | 1.000 | 0.998 | 0.500 |
