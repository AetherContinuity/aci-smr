# Exploratory SIMS sensitivity
Source Barber Fig 3, DOI 10.1038/s41598-020-72862-2, supplied WebP 1536x646. Executed Python PIL/NumPy extraction. Axes front 134,727,43,565; back 925,1528,41,565. Crop y280:400, x from one third plot width to x1-2. For t=20,30,40,50 masks blue b-r>t and b-g>t; red r-g>t and r-b>t; green g-r>t and g-b>t; purple r-g>t and b-g>t and abs(r-b)<90. Median y per nonempty column then median y across columns, convert via 10^(21-6*(y-y0)/(y1-y0)). Ratios of separate medians, not paired points.
Threshold | front primary/repeat | back primary/repeat
20 | 1.720 / 1.653 | 1.740 / 1.683
30 | 1.743 / 1.698 | 1.717 / 1.717
40 | 1.778 / 1.698 | 1.763 / 1.717
50 | 1.814 / 1.698 | 1.786 / 1.740
Matching columns blue/red/green/purple:
front 20:215/392/173/394; 30:184/390/131/392; 40:164/386/94/387; 50:134/382/62/367.
back 20:238/400/166/400; 30:210/398/121/400; 40:183/396/73/395; 50:145/394/25/377.
Strong selection bias possible; no statistical confidence interval. No threshold selected.
Run 7 archived CSV blob 4645b26ca24641fd7dd19927caa35f014d3daa4c, experiment 3 complete decay Ge72/Ge70:
JEFF-3.2 A: 1.75034
JEFF-3.2 B: 1.75084
JEFF-3.2 C: 1.71353
JEFF-3.2 D: 1.71787
ENDF/B-VIII.0 A: 1.81741
ENDF/B-VIII.0 B: 1.81795
ENDF/B-VIII.0 C: 1.77672
ENDF/B-VIII.0 D: 1.78148
Descriptive comparison only; sample identity inferred from nominal concentration, calibration uncertainty unknown. No new reactor runs. Phase 0A INCONCLUSIVE; 0B/0C not opened.
