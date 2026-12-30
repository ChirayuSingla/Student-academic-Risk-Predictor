"""Score one profile with the same feature contract used during training."""
import pandas as pd

from .config import NUMERIC
from .data import validate_inputs
from .evaluation import positive_probability


def estimate(values, model_name, models, metadata):
    student = validate_inputs(pd.DataFrame([values]))
    profile = student.iloc[0].to_dict()
    unsupported = []
    for name, value in profile.items():
        if name in NUMERIC:
            lower, upper = metadata["training_numeric_ranges"][name]
            supported = lower <= value <= upper
        else:
            supported = value in metadata["training_categories"][name]
        if not supported:
            unsupported.append(name)
    return {
        "values": profile,
        "model": model_name,
        "probability": float(positive_probability(models[model_name], student)[0]),
        "threshold": metadata["threshold"],
        "unsupported_features": unsupported,
        "run_id": metadata["run_id"],
    }
