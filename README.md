# Retrospective Student Academic Risk Classification Using Interpretable Machine Learning

Can a model identify final mathematics failures without using any grade columns? This study revisits that question using 395 records from the UCI Student Performance dataset. On the 79-student held-out split, logistic regression and the decision tree each found 18 of 26 failures. The models flagged 36 and 40 students respectively. The study uses historical data and does not establish how the models would perform in an early-intervention program.

[Results](#verified-results-and-baseline-comparison) · [Run the Streamlit demo](#reproduce-on-windows-python-31210) · [Reproduce the research](#reproduce-the-publication-analysis) · [Manuscript PDF](publication/Final_IEEE_Access_Manuscript.pdf)

Chirayu Singla, Yuvraj Singh, and Rajay Vedaraj I S, Department of Computer Science and Engineering, Vellore Institute of Technology, Vellore, Tamil Nadu, India.

## How many profiles would an educator review?

At the fixed 0.5 cutoff, logistic regression required four fewer reviews than the tree for the same number of detected failures. Both missed eight students. The table shows why a team choosing a screening rule would need to specify its review capacity alongside its recall target.

| Rule | Profiles flagged | False alarms | Failures missed | F2 |
| --- | ---: | ---: | ---: | ---: |
| Logistic regression | 36 | 18 | 8 | 0.643 |
| Decision tree | 40 | 22 | 8 | 0.625 |
| Flag everyone | 79 | 53 | 0 | 0.710 |

The training folds selected the tree before the held-out evaluation. The paired bootstrap interval for the held-out F2 difference between logistic regression and the tree spans zero (−0.114 to 0.142). [Held-out counts](publication/results/heldout_metrics.csv) · [Paired intervals](publication/results/paired_differences.csv)

The [working demo](#research-prototype) shows the decision path for a fictional profile. The [engineering audit](docs/ENGINEERING_REVIEW.md) explains how a training run reaches the app.

## Research overview and objectives

This study classifies final mathematics failure in the public UCI cohort while excluding all three grade columns from model inputs. It audits the preserved logistic-regression (LR) and decision-tree (DT) experiment and explores whether its conclusions hold under simple baselines, nested resampling, model diversity, feature exclusions, calibration diagnostics and subgroup analysis. Its contribution is a reproducible sensitivity assessment of a small retrospective classification task.

The problem is `At Risk = 1[G3 < 10]`. The objective is to describe discrimination, probability error, referral workload and uncertainty without implying that recorded predictors were available at a useful early cutoff. No independent institution, prospective cohort or intervention study is evaluated.

## How the experiment reaches the app

```mermaid
flowchart TD
  A["UCI mathematics CSV · 395 rows"] --> B["Check file digest, schema and G3 target"]
  B --> C["316 training rows · 30 non-grade fields"]
  B --> D["79 held-out rows"]
  C --> E["Fit preprocessing within each fold · tune LR and tree"]
  E --> F["Select by training CV F2 · refit both pipelines"]
  F --> G["Score both models and two baselines"]
  D --> G
  G --> H["Verify run, reports, predictions and explanations"]
  H --> I["Local run directory"]
  I --> J["StudentLens · cached pipelines and run metadata"]
  K["Streamlit session · fictional profile"] --> L["Validate and normalize all 30 inputs"]
  J --> L
  L --> M["Score, training-range warnings and local explanation"]
```

The scikit-learn pipeline keeps fitted preprocessing beside each classifier. The small CSV fits in memory and the saved split records preserve row order. Streamlit shares fitted models across sessions while each profile stays in its own session. [Training](src/run_pipeline.py) and [scoring](src/inference.py) share the [feature contract](src/data.py). Only load trusted local joblib files. Checksums detect changes relative to the supplied manifest, and anyone with write access to both files can replace both.

## Data and licence

Paulo Cortez (2008), [Student Performance](https://archive.ics.uci.edu/dataset/320/student+performance), DOI [10.24432/C5TG7T](https://doi.org/10.24432/C5TG7T), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Mathematics: 395 rows, 33 original columns, 30 non-grade predictors, 130 failures and 265 passes, no missing values. The frozen split contains 316 training and 79 test rows (26 failures, 53 passes). Portuguese data are supplied as source material and are not pooled or used for external validation. Original data bytes and attribution are preserved in `data/` and `data/provenance.json`.

The repository previously had no project-wide licence. [LICENSE](LICENSE) records that fact and the scope of third-party permissions; it grants no new rights over author-owned code or manuscript. An open-source licence needs rights-holder approval before release.

## Methodology and model descriptions

Training-only pipelines impute numeric values by median and categories by mode, encode categories with first-level dropping, and scale numeric LR inputs. LR searches 16 configurations, DT 60, using stratified five-fold cross-validation, F2 selection with recall and ROC-AUC tie breaks, and optional balanced class weights. No SMOTE or synthetic records are used. The threshold stays 0.5. DT remains the application default selected using training CV. LR supplies grouped log-odds contributions; DT supplies the exact decision path and leaf support.

Random forest and gradient boosting each use a bounded four-configuration exploratory search. Repeated nested validation uses five outer folds repeated twice on only the original 316 training rows, with full five-fold inner retuning. Fold scores are dependent and are summarized by mean and sample SD, not independent confidence intervals.

## Verified results and baseline comparison

The following values are recalculated from saved probabilities and checked against fitted models. LR/DT are the original held-out experiment. RF/GB and all revision analyses are exploratory because the same test cohort was already examined.

| Model | Precision | Recall | F2 | ROC-AUC | AP | Brier |
|---|---|---|---|---|---|---|
| Logistic regression | 0.500 | 0.692 | 0.643 | 0.744 | 0.598 | 0.207 |
| Decision tree | 0.450 | 0.692 | 0.625 | 0.693 | 0.569 | 0.216 |
| Random forest | 0.583 | 0.538 | 0.547 | 0.723 | 0.676 | 0.209 |
| Gradient boosting | 0.647 | 0.423 | 0.455 | 0.721 | 0.564 | 0.197 |
| Majority | 0.000 | 0.000 | 0.000 | 0.500 | 0.329 | 0.329 |
| Always-At-Risk | 0.329 | 1.000 | 0.710 | 0.500 | 0.329 | 0.671 |
| Prevalence probability | 0.000 | 0.000 | 0.000 | 0.500 | 0.329 | 0.221 |
| Prior failure | 0.647 | 0.423 | 0.455 | 0.655 | 0.464 | 0.266 |

LR confusion matrix is [[35,18],[8,18]], DT [[31,22],[8,18]], in observed/predicted pass-fail order. Both identify 18/26 failures, with recall 0.692 and Wilson interval 0.500–0.835. LR flags 36/79 and DT 40/79 students. Always-At-Risk flags 79/79 and exceeds both on F2; the selective models improve precision and reduce workload. Majority matches LR accuracy while detecting no failures. AP denotes non-interpolated average precision. Smaller Brier scores are better.

## Calibration, subgroup analysis and ablations

Nested-search sigmoid ensembles use three training calibration folds. Their held-out recall falls to 2/26 = 0.077 at 0.5, despite Brier improving to 0.197 (LR) and 0.202 (DT), versus prevalence 0.221. These models are diagnostic extensions and are not substituted into the app.

Recorded sex, address and school slices retain positive and negative denominators and Wilson intervals. For LR, recorded-F false positives are 14/26 and recorded-M 4/27; DT gives 9/26 and 13/27. Recall uses 12/17 and 6/9 positives. These small, overlapping groups cannot establish fairness or transportable disparities.

Ablations retune LR/DT without absences, without failures, and using a defined reduced set of 15 inputs on identical outer folds. Outer-validation AP permutation importance and coefficient stability describe fitted associations. Results and figures are in [publication/results](publication/results) and [publication/figures](publication/figures). Class-stratified paired bootstrap intervals condition on this cohort, fixed models and observed prevalence; they omit retraining and school clustering.

## Research prototype

The Streamlit application guides profile entry, runs the original models and displays explanations and held-out evaluation. Inputs remain in session memory. Use fictional profiles when demonstrating; personal names are unnecessary for model inference. App tests demonstrate software behavior, not educational effectiveness.

![StudentLens school and background form with an optional profile label](docs/profile.png)

### Reproduce a fictional example

Start with the saved training medians and modes. Set age to 17, previous class failures to 1 and total absences to 6. The default decision tree returns **At Risk** with a score of **56.7%** at the 50% cutoff. The leaf contains 23 training rows. The tree uses class weights, so the score differs in meaning from an observed failure frequency.

```python
from src.artifacts import load_artifacts
from src.inference import estimate

models, run = load_artifacts()
profile = dict(run["input_defaults"], age=17, failures=1, absences=6)
result = estimate(profile, run["selected_model"], models, run)
print(result["model"], format(result["probability"], ".1%"))
```

![Decision tree estimate and three conditions followed for the practice profile](docs/estimate.png)

## Limitations

The cohort is small and historical, with two schools, only 26 failing test students and unknown predictor timing. Total absences may include late-year information. Excluding grades or absences cannot establish prospective availability. No external validation, causal effect, operational fairness guarantee or student-outcome benefit is claimed. Future work requires timestamped prospective features, a predeclared cutoff, independent cohorts, contextual ethics review and evaluation of support outcomes.

## Reproduce on Windows Python 3.12.10

Install 64-bit Python 3.12.10 and run from the repository root. The setup script creates a fresh `.venv` using the 52-package lock.

### Launch with the supplied models

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File scripts/setup.ps1
$python = ".venv/Scripts/python.exe"
& $python -m pip check
& $python -m src.doctor
& $python -m streamlit run app.py --server.address 127.0.0.1
```

Open the local address printed by Streamlit. Use a fictional profile and leave the optional label blank if you prefer. Model settings apply to the next submission. To compare the same entries, select the other model, edit the profile and submit again.

### Check the supplied experiment

```powershell
& $python -m src.verify --report .diagnostics/audit.json
& $python -m pytest -q
& $python scripts/smoke_streamlit.py
```

The source warning identifies edits since the original fit. Verification checks the archived source against the training manifest and recomputes the saved scores from both pipelines. The tests also exercise validation, edits, resets, explanations and artifact failures. The HTTP smoke test starts its own short-lived server and writes logs under `.diagnostics/`.

### Refit and inspect an isolated run

```powershell
$run = Join-Path (Get-Location) (".diagnostics/runs/" + [guid]::NewGuid())
& $python -m src.run_pipeline --output-dir $run
& $python -m src.verify --artifact-root $run --strict-source
$env:STUDENTLENS_RUN = $run
& $python -m streamlit run app.py --server.address 127.0.0.1
```

The pipeline requires a new destination. Omitting `--output-dir` selects a unique directory under `.diagnostics/runs/`. Inspect `results/verification.json`, `results/metrics_summary.csv` and `models/training-source/` inside that directory. After stopping the demo, run `Remove-Item Env:STUDENTLENS_RUN` to select the supplied files again. This setting is read by the app. The verifier uses its explicit `--artifact-root` argument.

### Explore an experiment in the notebook

Open [01_explore_results.ipynb](notebooks/01_explore_results.ipynb) in an environment with the project dependencies and an IPython kernel. The notebook reads the supplied experiment by default. To explore a replay, set `STUDENTLENS_RUN` to its absolute directory before starting the kernel. The metrics, plots and final audit use the same directory. IPython is optional for the app and training commands.

### Reproduce the publication analysis

The fresh replay compared 38 result files. All 16 CSVs matched exactly on scientific values, including 6,320 outer-validation predictions. All 12 models produced identical probabilities on all 395 records. Seven files differed in timing, environment or serialization details. The audit also reconstructed all seven manuscript tables. [Investigation and figure checks](docs/PUBLICATION_REPLAY.md) · [Per-file results](docs/publication-replay.json)

Run these commands in PowerShell from the project root. Each run needs a new directory. The runner refuses to reuse an existing one, including the supplied publication folder.

```powershell
$python = ".venv/Scripts/python.exe"
$env:RISK_PUBLICATION_OUTPUT = Join-Path (Get-Location) (".diagnostics/publication-" + [guid]::NewGuid())
& $python publication/source/run_experiments.py
if ($LASTEXITCODE) { throw "Experiment failed. Inspect the run directory before retrying." }
& $python publication/source/verify_outputs.py
if ($LASTEXITCODE) { throw "Scientific checks failed." }
& $python publication/source/audit_final.py
if ($LASTEXITCODE) { throw "Comparison failed. Inspect the difference above." }
& $python publication/source/make_figures.py
if ($LASTEXITCODE) { throw "Figure export failed." }
Get-Content (Join-Path $env:RISK_PUBLICATION_OUTPUT 'experiment_verification.json') -Raw
```

The runner refits the original searches, four model families, ten outer folds, retuned ablations and calibration ensembles. It computes 2,000 paired stratified bootstrap resamples. The audit compares scientific tables, JSON records and fitted model predictions against the archive. Read `experiment_verification.json` in the new directory for per-file results. Seven plots are exported there under `figures/`.

For a read-only check of the supplied results, clear `RISK_PUBLICATION_OUTPUT` with `Remove-Item Env:RISK_PUBLICATION_OUTPUT -ErrorAction SilentlyContinue` and run the two verification scripts. The audit labels this mode `saved results only`. Only select trusted local experiment directories because the auditor deserializes model files.

The experiment dependencies are in `publication/reproducibility/requirements-experiments.txt`; the root lock also supports the app and tests. To author the final package, use a separate document environment with `python-docx`, `reportlab`, `pypdf`, Pillow and a PDF renderer, run `publication/source/prepare_final.py`, then `publication/source/export_word.ps1 -Files publication/Final_IEEE_Access_Manuscript.docx`. Microsoft Word exports the matching PDF. Authoring is separate from model execution.

## Repository structure and evidence

- `src/`, `app.py`, `scripts/`, `tests/`: active training, verification, app and checks.
- `data/`, `models/`, `results/`: preserved dataset, original fitted models and evidence.
- `models/training-source/`: authenticated historical source snapshots.
- `publication/source/`: exploratory experiments, independent audit and final authoring source.
- `publication/results/`, `publication/tables/`, `publication/figures/`: full scientific evidence and manuscript assets.
- `publication/reproducibility/`: portable historical project snapshot and separate dependency lists; historical copies are intentional.
- `publication/final/`: new verification, reference and layout records.
- `notebooks/`: optional cleared exploration notebook; Jupyter is not needed to run the app.

## Manuscript, reports and publication status

**Manuscript submitted**, as confirmed by Chirayu Singla on 4 November 2026. Acceptance and publication have not been confirmed. The submission venue, submission date and manuscript identifier are not recorded here; the IEEE Access filenames identify the prepared document format, not a confirmed publication. [Final manuscript PDF](publication/Final_IEEE_Access_Manuscript.pdf) · [editable DOCX](publication/Final_IEEE_Access_Manuscript.docx) · [Technical audit](publication/Final_Technical_Audit.pdf) · [Reproducibility report](publication/Final_Reproducibility_Report.pdf) · [Submission checklist](publication/IEEE_Access_Submission_Checklist.pdf) · [Results appendix](publication/Experiment_Results_Appendix.pdf) · [Release notes](Repository_Release_Notes.md).

The preparation checklist records biographies, author declarations, ORCID details, correspondence confirmation and a code-licence decision as author actions. Their completion since submission has not been reverified. The proposed v1.0.0 release is prepared locally; publication and Zenodo archival require approval. No project DOI has been assigned. Historical documents remain as provenance; use the `Final_` files for this revision.

## Citation and authors

Use [CITATION.cff](CITATION.cff) for the repository and cite the dataset separately. Suggested repository citation: Chirayu Singla, Yuvraj Singh, and Rajay Vedaraj I S, “Retrospective Student Academic Risk Classification Using Interpretable Machine Learning,” research software and submitted manuscript, https://github.com/ChirayuSingla/Student-academic-Risk-Predictor, accessed 4 November 2026. The intended release version is v1.0.0, currently unreleased; do not cite an invented journal volume or DOI.

Correspondence in the supplied manuscript: Rajay Vedaraj I S, rajay@vit.ac.in (author confirmation required). No author biography or institutional approval is inferred from affiliation.
