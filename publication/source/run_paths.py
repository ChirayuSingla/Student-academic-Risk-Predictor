"""Keep the shipped experiment read-only and give every replay its own results."""
import os
from pathlib import Path


PUBLICATION = Path(__file__).resolve().parents[1]


def run_directory(*, create=False):
    configured = os.environ.get("RISK_PUBLICATION_OUTPUT")
    if configured is None and not create:
        return PUBLICATION
    if not configured or not configured.strip():
        raise ValueError("Set RISK_PUBLICATION_OUTPUT to a new run directory. See README.md.")
    run = Path(configured).resolve()
    if run == PUBLICATION or PUBLICATION in run.parents:
        raise ValueError("Choose a run directory outside the archived publication folder.")
    if create:
        # Exclusive creation prevents stale outputs and competing writers sharing a run.
        run.mkdir(parents=True, exist_ok=False)
    elif not (run / "results/data_checks.json").is_file():
        raise FileNotFoundError(f"Publication run missing or incomplete: {run}")
    return run
