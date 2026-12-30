"""Load local research pipelines against a trusted run manifest."""
import hashlib
import io
import json
from importlib.metadata import version

import joblib

from .config import FEATURES, ROOT
from .utils import sha256

MODEL_NAMES = {"logistic_regression", "decision_tree"}


def read_metrics(root, metadata):
    """Reject reports accidentally copied across runs, including equal-sized splits."""
    scores = json.loads((root / "results/metrics.json").read_text(encoding="utf-8"))
    for name in MODEL_NAMES:
        path = root / "models" / f"{name}_metadata.json"
        record = json.loads(path.read_text(encoding="utf-8"))
        if (record["run_id"] != metadata["run_id"]
                or record["model_sha256"] != metadata["model_sha256"][name]
                or record["threshold"] != metadata["threshold"]
                or record["test_metrics"] != scores[name]):
            raise ValueError(f"Held-out results do not match this run: {name}")
    return scores


def artifact_signature(root=ROOT):
    """Include model bytes in the Streamlit cache key, not only metadata bytes."""
    directory = root / "models"
    return (sha256(directory / "metadata.json"),
            tuple((name, sha256(directory / f"{name}.joblib")) for name in sorted(MODEL_NAMES)))


def load_artifacts(root=ROOT):
    directory = root / "models"
    metadata = json.loads((directory / "metadata.json").read_text(encoding="utf-8"))
    if set(metadata["model_sha256"]) != MODEL_NAMES or metadata["selected_model"] not in MODEL_NAMES:
        raise ValueError("Model metadata must describe both supported research pipelines.")
    if metadata["input_features"] != FEATURES:
        raise ValueError("Model metadata does not match the approved input features.")
    threshold = metadata.get("threshold")
    if type(threshold) not in (float, int) or not 0 <= threshold <= 1:
        raise ValueError("The model threshold must be a number in [0, 1].")
    for package in ("numpy", "pandas", "scipy", "scikit-learn", "joblib"):
        expected = metadata["environment"]["packages"][package]
        if version(package) != expected:
            raise ValueError(f"Saved models require {package}=={expected}; found {version(package)}. "
                             "Install requirements.txt using the project virtual environment's Python.")
    # Check every file before loading either pickle. Only use artifacts from trusted sources.
    payloads = {}
    for name, expected in metadata["model_sha256"].items():
        payload = (directory / f"{name}.joblib").read_bytes()
        if hashlib.sha256(payload).hexdigest() != expected:
            raise ValueError(f"Saved model integrity check failed: {name}")
        payloads[name] = payload
    models = {name: joblib.load(io.BytesIO(payload)) for name, payload in payloads.items()}
    for name, model in models.items():
        if model.feature_names_in_.tolist() != FEATURES:
            raise ValueError(f"Saved model input schema mismatch: {name}")
    return models, metadata
