# StudentLens engineering review

## Scope and original behavior

The active project has two execution paths. Training starts in [run_pipeline.py](../src/run_pipeline.py) and the local demo starts in [app.py](../app.py). The publication extension has separate scripts, saved outputs and a historical reproducibility copy. The notebook reads saved results. The source under `models/training-source/` records the historical experiment. Editing those copies would destroy the comparison with the original run.

The preserved design already answers several important review questions. A file digest pins the mathematics cohort. G3 defines the binary outcome and all three grades are excluded before fitting. A stratified split leaves 316 training and 79 test rows. Both searches fit imputation, encoding and any scaling inside each training fold. A five-fold search evaluates 16 logistic and 60 tree configurations, giving 380 candidate fits plus refits. The selection rule maximizes mean F2, then recall and ROC-AUC. The decision tree won on training folds. Checking the held-out results after selection keeps test labels out of that choice.

## Audit and implementation priorities

| Severity | Finding | Priority and disposition |
|---|---|---|
| Critical | The default training command wrote directly into the supplied model and result directories. A late failure could leave a mixture of experiments under the paths cited in the manuscript. | 1. Stage new runs and require a successful audit before publication to a fresh local directory. |
| High | A profile score could be relabeled using a later run's threshold. The performance panel read an independent summary CSV and repeated fixed held-out counts. | 2. Keep the classification cutoff with the submission and check the evaluation against each model's run record. |
| High | The old verifier wrote to tracked evidence, relied on assertions that Python can disable, and checked archived source only for files that differed from the working tree. | 3. Make reports opt-in, reject optimized execution, verify every archived source and check inference ranges against training rows. |
| High | The demo required a personal name alongside sensitive responses. The form presented a model output as a personal probability despite uncertain calibration. | 4. Accept an optional fictional label, keep it out of scoring and display the score, cutoff and associations. |
| Medium | Training replay lacked a direct way to load or recheck the newly produced run. A second read opened model files after checking their hashes. | Include the run location in the app cache key, add a verification CLI path and deserialize the checked in-memory bytes. |
| Medium | Constructing the inference frame with a fixed column list silently removed extra keys. Numeric strings could pass validation and fail the training-range check. | 5. Validate the entire submitted mapping first and use its normalized representation throughout. |
| Cosmetic | Repeated introductory guidance, generic branding, a hard-coded field count and duplicated progress labels competed with the four-step form. | Use a compact cohort heading, one progress indicator and a count derived from the feature list. |

## Technical decisions and trade-offs

1. **Preserve a run as a unit.** The pipeline copies the source and dependency files before tuning. It writes into a temporary sibling directory and verifies the staged outputs with strict source checking. A same-volume rename exposes the finished directory. Existing paths fail early. Each replay costs disk space and callers must use the printed path. A force-killed process can leave a hidden staging directory. The default local runs are ignored by Git.
2. **Keep scoring independent of the form.** [Inference](../src/inference.py) accepts one mapping, validates it against the training contract and retains the normalized values, run ID, cutoff, model and score. A valid absence count above the observed training maximum receives a warning. Checking each individual range is inexpensive but cannot establish support for combinations of values. The original cutoff for pre-update session results was 0.5. A run change suppresses explanations until the user resubmits.
3. **Make evidence checkable.** [Artifact loading](../src/artifacts.py) reads both small pipelines into memory, checks both hashes, then loads the checked bytes. This adds a small memory cost and assumes trusted local manifests. [Verification](../src/verify.py) replays preprocessing, compares held-out rows and scores, checks the tree path length and training leaf count against the fitted classifier, and checks that grouped logistic contributions reconstruct the log-odds. The default audit is read-only. An explicit report path keeps each new audit separate.
4. **Explain the cost of classification.** A score and category appear next to the rule that generated them. The research table derives review counts from confusion matrices and checks fitted-model metrics against the run records. If the report is missing or mismatched, the app can still explain a valid profile. Model performance requires a matching report. Settings affect the next submission. This adds a resubmission step when comparing two models.
5. **Keep the research boundary visible.** The only personal label is optional and stays outside the 30 inputs. Profile data lives in Streamlit session state. There is no account service, record database, queue or separate HTTP prediction endpoint. This keeps the experiment reproducible locally. The application has no access-control layer for real student records. Only the fitted resources are shared across sessions.

The original input CSVs and archived training files have byte-sensitive provenance hashes. Git attributes disable line-ending conversion for those paths, including the archived reproduction copy. Keep those files in their original encoding when moving between Windows and other machines.

## Review evidence

The original suite passed 27 tests. The revised suite passed 37 in a new Python 3.12.10 x64 environment. The environment check passed 170 checks and pip reported consistent requirements. The root artifact audit passed 12 groups with the expected historical-source warning. The independent core replay passed all 12 groups with strict source matching. Both 79-row prediction tables matched exactly after CSV parsing, including row IDs, targets, scores and decisions. The complete four-row metric summary also matched. Search timings, run IDs and serialized bytes can vary.

Both app model paths ran in Streamlit AppTest with the supplied and replayed pipelines. Local health and root HTTP requests returned 200. A Chrome session completed all four form steps on a fictional profile. At 390, 768 and 1300 CSS pixels, the initial form fit the viewport width. The [entry](profile.png) and [result](estimate.png) images show the actual app.

The publication output checks passed seven groups. The final publication audit compared the saved evidence with the existing local reproduction directory. The exploratory extension was not refitted in this review. The archived manuscript, authorship, licence status and historical test records describe their respective revisions.

## Interview assessment

**Why did the tree remain the default?** Its mean training CV F2 was 0.5375 versus 0.5101 for logistic regression. The holdout favored logistic regression on F2. Switching defaults after inspecting those rows would use the evaluation data for selection.

**What does the baseline reveal?** Always flagging everyone achieved 0.710 F2. The tree missed eight failures and raised 22 false alarms. Logistic regression missed eight and raised 18 false alarms. The always-positive baseline points to a missing operational constraint. A follow-up study needs an agreed review capacity and measured costs of missed cases before choosing a threshold.

**Can this support early intervention?** The two schools supplied historical observations with uncertain feature timing. Year-total absences could encode information unavailable at a useful cutoff. The next experiment needs timestamped predictors, a predeclared decision date, a new cohort and a plan to evaluate educational outcomes. Additional tuning on this holdout cannot answer that question.
