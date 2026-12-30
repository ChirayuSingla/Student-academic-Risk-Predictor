"""Regression cases for archive protection and complete scientific comparisons."""
import pytest

from publication.source.compare_runs import compare_csv, compare_runs
from publication.source.run_paths import PUBLICATION, run_directory


def test_default_audit_is_read_only_and_training_requires_a_destination(monkeypatch):
    monkeypatch.delenv("RISK_PUBLICATION_OUTPUT", raising=False)
    assert run_directory() == PUBLICATION
    with pytest.raises(ValueError, match="RISK_PUBLICATION_OUTPUT"):
        run_directory(create=True)
    monkeypatch.setenv("RISK_PUBLICATION_OUTPUT", str(PUBLICATION / "results"))
    with pytest.raises(ValueError, match="outside"):
        run_directory(create=True)


def test_run_is_exclusive_and_incomplete_results_are_rejected(tmp_path, monkeypatch):
    directory = tmp_path / "experiment"
    monkeypatch.setenv("RISK_PUBLICATION_OUTPUT", str(directory))
    assert run_directory(create=True) == directory
    with pytest.raises(FileExistsError):
        run_directory(create=True)
    with pytest.raises(FileNotFoundError, match="incomplete"):
        run_directory()


def test_missing_nested_search_cannot_pass(tmp_path):
    saved = tmp_path / "original"
    fresh = tmp_path / "fresh"
    (saved / "reproduction").mkdir(parents=True)
    fresh.mkdir()
    (saved / "reproduction/decision_tree_cv_results.csv").touch()
    with pytest.raises(ValueError, match="reproduction/decision_tree_cv_results.csv"):
        compare_runs(saved, fresh, None)
    with pytest.raises(ValueError, match="independent"):
        compare_runs(saved, saved, None)


def test_only_search_durations_are_exempt(tmp_path):
    saved = tmp_path / "saved.csv"
    fresh = tmp_path / "fresh.csv"
    header = "mean_fit_time,std_fit_time,mean_score_time,std_score_time,mean_test_f2,rank_test_f2\n"
    saved.write_text(header + "1,2,3,4,0.62,1\n")
    fresh.write_text(header + "4,3,2,1,0.62,1\n")
    name = "reproduction/logistic_regression_cv_results.csv"
    assert compare_csv(saved, fresh, name)["status"] == "exact"
    fresh.write_text(header + "4,3,2,1,0.63,1\n")
    with pytest.raises(AssertionError, match="mean_test_f2"):
        compare_csv(saved, fresh, name)
    fresh.write_text(header + "4,3,2,1,0.62,2\n")
    with pytest.raises(AssertionError, match="rank_test_f2"):
        compare_csv(saved, fresh, name)


def test_nested_summary_keeps_model_and_subset_labels(tmp_path):
    saved = tmp_path / "saved.csv"
    fresh = tmp_path / "fresh.csv"
    header = ",,f2,f2\n,,mean,std\nsubset,model,,\n"
    saved.write_text(header + "all,decision_tree,0.538,0.113\n")
    fresh.write_text(header + "no_failures,decision_tree,0.538,0.113\n")
    with pytest.raises(AssertionError):
        compare_csv(saved, fresh, "nested_summary.csv")
