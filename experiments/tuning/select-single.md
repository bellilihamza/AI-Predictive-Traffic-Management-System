# I4 selection, single (validation week)

Validation days 2026-03-23 to 2026-03-29 (7). Reference adaptive: mean wait 7.643 s, worst direction 9.099 s. Eligible = worst-direction wait at most 2% above the reference. Selected: **predictive(w=0.25,h=5)@i1_surge**.

| Configuration | Wait (s) | vs reference | Worst direction (s) | vs reference | Eligible |
|---|---:|---:|---:|---:|---|
| predictive(w=0.25,h=5)@i1_surge | 7.486 | -2.1 % | 8.824 | -3.0 % | yes |
| predictive(w=1,h=5)@i1_surge | 7.508 | -1.8 % | 8.887 | -2.3 % | yes |
| predictive(w=0.25,h=5)@i1_surge_900 | 7.540 | -1.3 % | 8.947 | -1.7 % | yes |
| predictive(w=1,h=5)@i1_surge_900 | 7.563 | -1.0 % | 9.169 | +0.8 % | yes |
| predictive(w=0.5,h=5)@i2_cap_025 | 7.580 | -0.8 % | 9.079 | -0.2 % | yes |
| predictive(w=1,h=5)@i2_cap_025 | 7.601 | -0.5 % | 9.057 | -0.5 % | yes |
| predictive(w=0.25,h=5)@i2_cap_025 | 7.629 | -0.2 % | 9.116 | +0.2 % | yes |
| predictive(w=0.5,h=5)@i1_surge | 7.644 | +0.0 % | 8.997 | -1.1 % | yes |
| predictive(w=0.25,h=5)@i2_cap | 7.711 | +0.9 % | 9.261 | +1.8 % | yes |
| predictive(w=0.25,h=5)@i3_guard_15 | 7.491 | -2.0 % | 9.371 | +3.0 % | no |
| predictive(w=0.25,h=5)@i3_guard | 7.493 | -2.0 % | 9.505 | +4.5 % | no |
| predictive(w=0.5,h=5)@i3_guard_15 | 7.509 | -1.8 % | 10.327 | +13.5 % | no |
| predictive(w=0.25,h=5)@baseline | 7.676 | +0.4 % | 9.905 | +8.9 % | no |
| predictive(w=1,h=5)@i2_cap | 7.689 | +0.6 % | 9.300 | +2.2 % | no |
| predictive(w=0.5,h=5)@i2_cap | 7.735 | +1.2 % | 9.433 | +3.7 % | no |
| predictive(w=0.5,h=5)@i1_surge_900 | 7.772 | +1.7 % | 9.387 | +3.2 % | no |
| predictive(w=0.5,h=5)@i3_guard | 7.869 | +3.0 % | 11.224 | +23.4 % | no |
| predictive(w=0.25,h=5)@i2_waiting_only | 7.876 | +3.0 % | 9.470 | +4.1 % | no |
| predictive(w=0.5,h=5)@i2_waiting_only | 7.985 | +4.5 % | 9.758 | +7.2 % | no |
| predictive(w=0.5,h=5)@baseline | 8.027 | +5.0 % | 11.741 | +29.0 % | no |
| predictive(w=1,h=5)@i2_waiting_only | 8.315 | +8.8 % | 10.463 | +15.0 % | no |
| predictive(w=1,h=5)@i3_guard_15 | 9.223 | +20.7 % | 14.581 | +60.2 % | no |
| predictive(w=1,h=5)@i3_guard | 9.933 | +30.0 % | 16.801 | +84.6 % | no |
| predictive(w=1,h=5)@baseline | 10.619 | +38.9 % | 18.857 | +107.2 % | no |
