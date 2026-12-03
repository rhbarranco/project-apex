# E017: bounded symbolic search, monthly S&P excess return (t+2)

Verdict: **PASSED VALIDATION GATES (holdout candidate; owner approval needed)**

Winner: `add(slog(f_earn_yield_pit),sub(sq(f_earn_yield_pit),f_long_rate_chg12))`; objective 0.9591 (1.0 = historical mean).
Fold relative MSE (1950s, 60s, 70s, 80s): 0.955, 0.966, 0.987, 0.925
Ridge: 1.390, 1.592, 1.193, 1.011; dividend-yield OLS: 1.009, 1.013, 0.965, 0.999
Candidates beating the mean in all 4 folds: 231 of 4096.
Full-search null (199 circular-shift reruns): median best objective 0.9860, 5% 0.9705; search-adjusted p = 0.010.
Criteria: {"beats_div_yield_ols": true, "beats_mean": true, "beats_ridge": true, "below_1_in_3_of_4_folds": true, "search_adjusted_p_lt_0.05": true}

Resources: {"cpus": 2, "thread_caps": 1, "peak_rss_bytes": 163958784, "search_seconds": 0.6554098880000083, "null_seconds_total": 127.07744690299995, "null_searches": 199, "candidate_fold_fits_real": 16384, "candidate_fold_fits_total": 3276800, "fits_per_second_overall": 25653.540383595984, "this_invocation_seconds": 0.0009958589999996548}

Candidate ledger sha256 6da1d0b06344078ce11b367a641f2836fd2d98515458b89fb867b550999a3fca (results/E017/candidate_ledger.jsonl).
