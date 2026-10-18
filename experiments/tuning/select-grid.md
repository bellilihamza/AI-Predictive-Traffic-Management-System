# I4 selection, grid (validation week)

Validation days 2026-03-23 to 2026-03-29 (7). Reference adaptive: mean wait 10.113 s, worst direction 11.293 s. Eligible = worst-direction wait at most 2% above the reference. Selected: **none (the original controller stays)**.

| Configuration | Wait (s) | vs reference | Worst direction (s) | vs reference | Eligible |
|---|---:|---:|---:|---:|---|
| predictive(w=0.25,h=5)@baseline | 10.101 | -0.1 % | 12.419 | +10.0 % | no |
| predictive(w=0.25,h=5)@i1_surge | 10.158 | +0.4 % | 11.545 | +2.2 % | no |
