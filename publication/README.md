# Student academic risk manuscript and evidence

The manuscript was submitted, as confirmed by Chirayu Singla on 4 November 2026. The record does not identify the submission venue, date, or manuscript ID. Acceptance and publication are unconfirmed. The IEEE Access filenames identify the document format used for preparation.

| Start here | What it contains |
| --- | --- |
| [Manuscript PDF](Final_IEEE_Access_Manuscript.pdf) · [Word source](Final_IEEE_Access_Manuscript.docx) | The manuscript prepared on 2 November 2026 |
| [Technical audit](Final_Technical_Audit.pdf) · [Results appendix](Experiment_Results_Appendix.pdf) | Model checks, tables, and extended results |
| [Reproducibility report](Final_Reproducibility_Report.pdf) · [Final verification](final/) | Fresh experiment comparison, citation checks, and document parity |
| [Repository instructions](../README.md#reproduce-on-windows-python-31210) · [Release notes](../Repository_Release_Notes.md) | How to run the source and reproduce the scientific outputs |

The 2 November preparation checklist recorded biographies, declarations, institutional determination, and licence approval as pending. Their completion after submission has not been verified.

## Historical 1 November revision

The following description and `Revised_Manuscript.*` are the preserved 1 November revision. `SHA256SUMS.json` is its historical package manifest; source revisions after the initial Git commit are authenticated by Git history and `final/FINAL_SHA256SUMS.json`. Use the historical Git versions when checking the dated manifests. Original fitted models, data and training snapshots remain unchanged.

Prepared 1 November 2026. Start with Revised_Manuscript.pdf or the editable DOCX. The manuscript uses the official IEEE Access template and confines conclusions to retrospective classification.

[Supporting reports](Supporting_Reports.pdf) contain the 34-issue technical audit, experiment report, reproduction instructions and readiness checklist. Individual Markdown versions allow direct review. Reference_Verification.md records the original and new bibliography checks and retrieval limitations.

[Figures](figures/) are available as 600 dpi PNG and vector PDF/SVG. [Tables](tables/) contains the seven manuscript tables and complete numerical outputs. [Results](results/) includes trained extension models, saved row-level probabilities, nested folds, search results, bootstrap intervals and verification records.

[The reproducibility snapshot](reproducibility/project/) is a portable copy of the relevant original project and all new scripts. From that project directory install ../requirements-experiments.txt into a Python 3.12 environment, then run `python publication/source/run_experiments.py` and `python publication/source/make_figures.py`. The source scripts in the main package have the same content. Authoring dependencies are separate; Microsoft Word is needed for the exact DOCX-to-PDF export used here. Additional app/test dependencies are in the original lockfile.

The original experiment reproduced; 27 project tests passed and seven independent output checks passed. Calibration, ablation, subgroup and extra-model results are exploratory because the original test results were known. All tests of the original application are separate from evidence of educational effectiveness.

Historical checklist from the 1 November preparation: author biographies, funding/conflict and institutional ethics declarations, final author review, a versioned public code archive, ORCID/consent checks, and an assessment of venue fit. Submission was pending at that time; the current submitted status above supersedes that historical status. The completion of individual checklist items has not been reverified. No approval, funding, lack of conflicts, or prospective validation is inferred.
