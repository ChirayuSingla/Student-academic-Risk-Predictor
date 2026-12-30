import json
import shutil

import pytest

from src import run_pipeline
from src.artifacts import load_artifacts, read_metrics
from src.config import ROOT
from src.inference import estimate


@pytest.fixture(scope="module")
def bundle():
    return load_artifacts()


def test_scoring_normalizes_before_range_checks(bundle):
    models, metadata = bundle
    profile = dict(metadata["input_defaults"], age="17", absences="93")
    result = estimate(profile, "decision_tree", models, metadata)
    assert result["values"]["age"] == 17
    assert profile["age"] == "17"
    assert result["unsupported_features"] == ["absences"]
    assert result["threshold"] == metadata["threshold"]
    assert result["run_id"] == metadata["run_id"]


def test_scoring_rejects_extra_grade_before_projection(bundle):
    models, metadata = bundle
    profile = dict(metadata["input_defaults"], G3=9)
    with pytest.raises(ValueError, match="exactly"):
        estimate(profile, "decision_tree", models, metadata)


def test_report_from_another_run_is_rejected(tmp_path, bundle):
    _, metadata = bundle
    (tmp_path / "models").mkdir()
    (tmp_path / "results").mkdir()
    shutil.copyfile(ROOT / "results/metrics.json", tmp_path / "results/metrics.json")
    for path in (ROOT / "models").glob("*_metadata.json"):
        shutil.copyfile(path, tmp_path / "models" / path.name)
    path = tmp_path / "models/decision_tree_metadata.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    record["run_id"] = "unrelated-run"
    path.write_text(json.dumps(record), encoding="utf-8")
    with pytest.raises(ValueError, match="decision_tree"):
        read_metrics(tmp_path, metadata)


def test_training_preserves_existing_run(tmp_path):
    marker = tmp_path / "previous.txt"
    marker.write_text("preserved", encoding="utf-8")
    with pytest.raises(FileExistsError):
        run_pipeline.main(tmp_path)
    assert marker.read_text(encoding="utf-8") == "preserved"


def test_failed_training_never_publishes_partial_artifacts(tmp_path, monkeypatch):
    destination = tmp_path / "replay"

    def fail_after_write(stage):
        stage.mkdir()
        (stage / "incomplete").touch()
        assert not destination.exists()
        raise RuntimeError("verification failed")

    monkeypatch.setattr(run_pipeline, "_train", fail_after_write)
    with pytest.raises(RuntimeError, match="verification failed"):
        run_pipeline.main(destination)
    assert not list(tmp_path.iterdir())
