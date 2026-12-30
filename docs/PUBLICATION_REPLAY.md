# Publication replay

The fresh run reproduced the archived scientific results. All 12 fitted models gave exactly the same scores across 395 records, including the 79 held-out rows. At the study cutoff of 0.5, every classification matched. Reproducing the same cohort establishes repeatability. The holdout was previously inspected and the extensions remain exploratory.

The replay took 803.9 seconds with Python 3.12.10 and the six pinned experiment packages. It started with a new directory at `.diagnostics/publication-fresh-review`. It read the UCI mathematics CSV, the frozen split and original prediction files used to check the two core fits. It refit the original searches, four classifier families, ablations and calibration ensembles, completed both repeats of five outer folds, and generated 2,000 paired stratified bootstrap samples.

## Evidence

| Check | Outcome |
| --- | --- |
| 38 files in the results directory | 31 matched byte for byte. Seven differed for the reasons below. |
| 16 CSVs, including the two nested reproduction searches | Every parsed scientific value matched exactly. The comparison excluded four timing fields in each of four searches. |
| 10 JSON files | Nine matched exactly. The environment file recorded a different runtime and OS build. |
| 12 fitted pipelines | The maximum absolute score difference was zero over 4,740 model and row combinations. |
| Nested validation | 6,320 predictions matched. The audit recomputed 100 fitted-model and 40 baseline fold records. |
| Manuscript | All seven numbered table bodies matched after rounding. The 14 source table copies matched the archive. |
| Figures | All seven PNGs matched byte for byte. All seven PDFs matched after excluding creation dates. All seven SVGs matched after normalizing export dates and generated element IDs. |

Both held-out classifiers detected 18 of 26 failures. Logistic regression flagged 36 of 79 profiles and the decision tree flagged 40. The paired logistic-minus-tree F2 difference was 0.0179 with a 95% bootstrap interval of −0.1136 to 0.1424. This interval conditions on the fitted models and observed class counts.

## Why seven result files differed

- The four search CSVs contain per-run fit and scoring durations. The audit excludes only the mean and standard deviation of each duration. Hyperparameters, candidate ranks and validation scores all matched.
- The two calibrated joblib files retain search and refit timings inside three fitted members each. All six sets of sigmoid coefficients matched. The inner searches agreed on every field outside the four timing columns. One decision tree also differed in the byte padding between fields of its structured node array. Its named node fields, values and branch decisions matched. The auditor tests the models' schemas, probabilities and decisions directly.
- The environment record captures a different Windows build and elapsed time. The supplied run took 992.0 seconds. Both runs used the same Python build and scientific package versions.

## What the audit now catches

The previous comparison looked in a dated directory, silently skipped missing top-level CSVs and overlooked two nested search files. Both verification scripts wrote into the supplied evidence tree. The runner now requires a fresh destination and the scripts share the same run setting. The audit checks the complete file inventory, rejects reused originals, and labels a read-only archive check separately from a fresh comparison. Executing the runner against the completed directory failed at creation, before fitting.

The original evidence remains available in Git history and on disk. I checked 575 pre-run SHA-256 fingerprints across the data, fitted models, original results and publication files, excluding active source scripts and README files. All 575 matched. The five incoming GitHub documentation commits are part of the merged history. The replay directory holds the regenerated models, figures and raw records locally. The [machine-readable comparison](publication-replay.json) records the rerun separately from the historical verification reports.

See the [PowerShell reproduction commands](../README.md#reproduce-the-publication-analysis).
