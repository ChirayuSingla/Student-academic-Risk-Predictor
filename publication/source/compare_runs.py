"""Compare a complete local publication replay with the supplied evidence."""
import csv
import json

import joblib
import numpy as np
import pandas as pd

from src.evaluation import positive_probability


TIMINGS = {"mean_fit_time", "std_fit_time", "mean_score_time", "std_score_time"}
SEARCHES = {
    "random_forest_search.csv", "gradient_boosting_search.csv",
    "reproduction/logistic_regression_cv_results.csv",
    "reproduction/decision_tree_cv_results.csv",
}


def check_manuscript_tables(directory, scores, summary, groups, targets, training, test):
    """Reconstruct each published data row, including rounding and model labels."""
    families = {"LR": "logistic_regression", "DT": "decision_tree",
                "RF": "random_forest", "GB": "gradient_boosting"}
    variants = {**families, "Majority": "majority", "Always risk": "always_at_risk",
                "Prevalence": "prevalence", "Prior failure": "prior_failure"}
    inputs = {"All 30": "all", "No absences": "no_absences",
              "Reduced 15": "reduced_sensitive", "No failures": "no_failures"}

    def check(number, rows):
        path = directory / f"Table_{number:02}.csv"
        with path.open(encoding="utf-8-sig", newline="") as file:
            reader = csv.reader(file)
            next(reader)
            for line, (reported, calculated) in enumerate(zip(reader, rows, strict=True), 2):
                if reported != calculated:
                    raise ValueError(f"{path.name} row {line}: saved {reported}, calculated {calculated}")

    check(1, [[label, str(len(y)), str(len(y) - y.sum()), str(y.sum())]
              for label, y in [("Full", targets), ("Training", training), ("Test", test)]])
    for number, metrics in [(2, ["accuracy", "precision", "recall", "f2"]),
                            (3, ["f1", "roc_auc", "average_precision", "brier_score"])]:
        check(number, [[label, *[f"{scores.loc[name, key]:.3f}" for key in metrics]]
                       for label, name in variants.items()])

    nested = summary.loc["all"]
    check(4, [[label, *[f"{nested.loc[variants[label], (key, 'mean')]:.3f} ({nested.loc[variants[label], (key, 'std')]:.3f})"
                        for key in ("f2", "roc_auc")]]
              for label in (*families, "Prior failure", "Always risk")])
    check(5, [[title, label, *[f"{summary.loc[(subset, families[label]), (key, 'mean')]:.3f}"
                              for key in ("f2", "roc_auc")]]
              for title, subset in inputs.items() for label in ("LR", "DT")])
    check(6, [[label + suffix, *[f"{scores.loc[families[label] + suffix, key]:.3f}"
                                for key in ("brier_score", "recall", "f2")]]
              for label in ("LR", "DT") for suffix in ("", "__sigmoid")])
    by_sex = groups[groups.attribute == "sex"].set_index(["model", "group"])
    rows = []
    for label in ("LR", "DT"):
        for group in ("F", "M"):
            row = by_sex.loc[(families[label], group)]
            rows.append([label, group, f"{row.n} / {row.positives}", f"{row.recall:.3f}", f"{row.fpr:.3f}"])
    check(7, rows)


def compare_csv(reference, candidate, name):
    options = {"header": [0, 1], "index_col": [0, 1]} if name == "nested_summary.csv" else {}
    saved = pd.read_csv(reference, **options)
    replay = pd.read_csv(candidate, **options)
    if not saved.columns.equals(replay.columns):
        raise ValueError(f"{name}: column names or ordering changed")
    if name in SEARCHES:
        saved = saved.drop(columns=sorted(TIMINGS))
        replay = replay.drop(columns=sorted(TIMINGS))
    try:
        pd.testing.assert_frame_equal(saved, replay, check_exact=True)
        status = "exact"
    except AssertionError:
        # Only floating point scores may vary. Counts, ranks and IDs remain exact.
        discrete = saved.select_dtypes(exclude="floating").columns
        pd.testing.assert_frame_equal(saved[discrete], replay[discrete], check_exact=True, obj=name)
        pd.testing.assert_frame_equal(saved, replay, check_exact=False, atol=1e-11, rtol=1e-10, obj=name)
        status = "within_tolerance"
    return {"rows": len(saved), "status": status}


def compare_runs(saved, replay, features):
    if saved.resolve().samefile(replay):
        raise ValueError("The replay must be independent of the saved results.")
    # Discover outputs recursively so the original two tuning searches are covered.
    expected = {p.relative_to(saved).as_posix() for p in saved.rglob("*") if p.is_file()}
    actual = {p.relative_to(replay).as_posix() for p in replay.rglob("*") if p.is_file()}
    # The seven-group verifier must have written its receipt before this comparison.
    if expected != actual:
        raise ValueError(f"Missing files: {sorted(expected - actual)}. Unexpected files: {sorted(actual - expected)}")

    csvs, records, models = {}, [], {}
    byte_differences = []
    for name in sorted(expected):
        old, new = saved / name, replay / name
        if old.samefile(new):
            raise ValueError(f"Replay reuses an original file: {name}")
        if old.read_bytes() != new.read_bytes():
            byte_differences.append(name)
        if name.endswith(".csv"):
            csvs[name] = compare_csv(old, new, name)
        elif name.endswith(".json"):
            if name == "environment.json":
                continue
            if json.loads(old.read_text(encoding="utf-8")) != json.loads(new.read_text(encoding="utf-8")):
                raise ValueError(f"Scientific record changed: {name}")
            records.append(name)
        elif name.endswith(".joblib"):
            # Compare behavior on the full cohort. Only load trusted local runs.
            original, fitted = joblib.load(old), joblib.load(new)
            columns = list(original.feature_names_in_)
            np.testing.assert_array_equal(original.feature_names_in_, fitted.feature_names_in_)
            rows = features[columns]
            left = positive_probability(original, rows)
            right = positive_probability(fitted, rows)
            np.testing.assert_allclose(left, right, atol=1e-12, rtol=1e-12, err_msg=name)
            np.testing.assert_array_equal(left >= 0.5, right >= 0.5, err_msg=name)
            models[name] = float(np.max(np.abs(left - right)))
        else:
            raise ValueError(f"Unrecognized scientific output: {name}")

    environments = [json.loads((root / "environment.json").read_text(encoding="utf-8"))
                    for root in (saved, replay)]
    if environments[0]["packages"] != environments[1]["packages"]:
        raise ValueError("Scientific package versions differ between runs.")
    return {
        "files_compared": len(expected), "byte_differences": byte_differences,
        "csv": csvs, "json": records, "model_max_abs_probability_difference": models,
        "scored_rows_per_model": len(features), "packages": environments[1]["packages"],
        "elapsed_seconds": {"saved": environments[0]["elapsed_seconds"], "replay": environments[1]["elapsed_seconds"]},
        "runtime": {key: [env[key] for env in environments] for key in ("python", "platform")},
        "excluded_search_columns": sorted(TIMINGS),
    }
