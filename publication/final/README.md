# Final preparation evidence

This directory records the 2 November 2026 manuscript preparation. Chirayu Singla confirmed on 4 November that the manuscript had been submitted. Journal acceptance, publication, venue, submission date, and identifier are unconfirmed.

Start with the [manuscript PDF](../Final_IEEE_Access_Manuscript.pdf) or [editable Word source](../Final_IEEE_Access_Manuscript.docx). The older `Revised_Manuscript.*` exports and [historical checksums](../SHA256SUMS.json) record the 1 November revision. The [final checksums](FINAL_SHA256SUMS.json) describe the files as they existed during final preparation.

## Verification records

[experiment_verification.json](experiment_verification.json) records a completed isolated 761.8-second rerun and comparison of 14 scientific CSV outputs, eight scientific JSON records, baseline/subgroup/calibration checks and matching table-source copies. Search timings are excluded from equality comparisons. No original model or data bytes were changed.

[document_verification.json](document_verification.json) records source/PDF parity, author order, seven tables, seven figures, four native equations, 24 references and template geometry. [template_verification.json](template_verification.json) compares the actual file with the official download. All ten manuscript pages were inspected; render images remain local in the ignored review directory.

[citation_validation.json](citation_validation.json) records official CFF 1.2.0 schema validation. [reference_verification.json](reference_verification.json) and [Reference_Review.md](Reference_Review.md) distinguish registry evidence, fallback evidence and unresolved verification. [repository_inventory.json](repository_inventory.json) hashes the inspected scientific source and output files. Author-input items were listed in the preparation checklist; their completion since submission has not been reverified.

## Release status

The release notes and metadata are prepared. The preparation package did not create a public release, tag, Zenodo deposit, or DOI. The local source archive under `releases/` is an unpublished review bundle excluded from Git. Its manifest records the exact commit. Code licensing, third-party template rights, biographies, author declarations and institutional/ORCID confirmation were recorded as preparation tasks. Their completion since submission has not been reverified; the current status note above supersedes historical pre-submission wording.
