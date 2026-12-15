# Deviations from the preregistration

1. **OEIS download.** The frozen code fetched from OEIS's search page. The site answered 403, and its robots.txt excludes that page for automated tools. We should have checked this before freezing. We used [OEIS's official data export](https://github.com/oeis/oeisdata/tree/4061f521d552fb414d05d1b7d3d77ef55902cbfb) instead, through [`checks/load_oeis.py`](checks/load_oeis.py). The selection rule, test code and analysis are unchanged: 402,819 entries read, 183 with keyword "core", 152 kept by the frozen rule.
2. **Order.** Because of this, EXTERNAL-8 ran by hand about 5 minutes after the script ended, when the RECUR-8, GUIDE-8 and CHAMPION-8 results were already known. Nothing in it could be changed: the frozen hashes were checked before and after. While diagnosing the 403 we opened one search page and saw the start of the prime sequence.
3. **Publication in parts.** Release 1 came out while RECUR-8 was running. Partial rows were published without a verdict.

No seeds, arms, bars or tests were changed.
