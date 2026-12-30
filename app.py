"""Guided Streamlit assessment using the saved, grade-free research models."""
import os
from pathlib import Path

import pandas as pd
import streamlit as st

from src.artifacts import artifact_signature, load_artifacts as read_artifacts, read_metrics
from src.config import FEATURES, ROOT
from src.inference import estimate
from src.explainability import logistic_local_explanation, tree_local_explanation
from src.ui import LABELS, STEPS, context_card, field, friendly_tree_feature, header, review_table, school_code, stepper, styles

st.set_page_config(page_title="Retrospective Academic Risk Research", page_icon="📘", layout="wide")
styles()


@st.cache_resource
def load_artifacts(root, signature):
    return read_artifacts(root)


def initialize_profile():
    st.session_state["profile"] = {name: None for name in FEATURES}
    st.session_state["student_name"] = ""
    st.session_state["step"] = 0
    st.session_state["result"] = None
    st.session_state["page"] = "profile"
    st.session_state["form_error"] = None
    for name in FEATURES + ["review_confirmed", "student_name_input", "school_input"]:
        st.session_state.pop(name, None)


def edit_profile():
    st.session_state["page"] = "profile"
    st.session_state["step"] = 0
    st.session_state.pop("review_confirmed", None)
    st.session_state["form_error"] = None


def submit_step(backwards, names, models, metadata):
    """Commit form values before the next page render, retaining non-widget draft state."""
    saved = st.session_state["profile"]
    values = {name: st.session_state.get(name) for name in names}
    school_error = None
    if "school" in names:
        try:
            values["school"] = school_code(st.session_state.get("school_input", ""))
        except ValueError as error:
            values["school"] = None
            school_error = str(error)
    saved.update(values)
    if st.session_state["step"] == 0:
        st.session_state["student_name"] = st.session_state.get("student_name_input", "").strip()
    st.session_state["form_error"] = None
    if backwards:
        st.session_state["step"] -= 1
        return
    if school_error:
        st.session_state["form_error"] = school_error
        return
    missing = [LABELS[name] for name in names if values[name] is None]
    if missing:
        st.session_state["form_error"] = "Complete these fields to continue: " + ", ".join(missing) + "."
    elif st.session_state["step"] < len(STEPS) - 1:
        st.session_state["step"] += 1
    elif not st.session_state.get("review_confirmed", False):
        st.session_state["form_error"] = "Review your entries and check the confirmation before requesting an estimate."
    else:
        try:
            st.session_state["result"] = estimate(saved, st.session_state["model"], models, metadata)
            st.session_state["result"]["student_name"] = st.session_state["student_name"]
            st.session_state["page"] = "result"
        except (ValueError, TypeError) as error:
            st.session_state["form_error"] = f"Check the student information: {error}"


def render_profile(models, metadata):
    step = st.session_state["step"]
    stepper(step)
    saved = st.session_state["profile"]
    completed = sum(value is not None for value in saved.values())
    with st.container(key="assessment-layout"):
        main, guide = st.columns([2, 1], gap="large")
        with guide:
            context_card(completed)
        with main:
            _, title, description, names = STEPS[step]
            with st.form(f"profile_step_{step}", border=True):
                st.header(title)
                st.caption(description)
                if step == 0:
                    st.text_input("Profile label (optional)", value=st.session_state.get("student_name", ""),
                                  key="student_name_input", max_chars=100,
                                  placeholder="e.g. Practice profile A")
                if step == 2:
                    st.info("Attendance note: UCI records total absences. Its early-cutoff availability has not been established.")
                for start in range(0, len(names), 2):
                    columns = st.columns(2, gap="medium")
                    for column, name in zip(columns, names[start:start+2]):
                        with column:
                            field(name, saved[name])
                if step == len(STEPS) - 1:
                    st.divider()
                    with st.expander("Review your earlier entries"):
                        st.dataframe(review_table(saved, st.session_state.get("student_name")), hide_index=True, width="stretch")
                    st.checkbox("I have reviewed the entries for this student.", key="review_confirmed")
                st.divider()
                back_column, next_column = st.columns([1, 2])
                with back_column:
                    st.form_submit_button("Back", key="back", disabled=step == 0, width="stretch",
                                          on_click=submit_step, args=(True, names, models, metadata))
                with next_column:
                    st.form_submit_button("Get risk estimate" if step == len(STEPS) - 1 else "Continue",
                                          key="continue", type="primary", width="stretch",
                                          on_click=submit_step, args=(False, names, models, metadata))
                if st.session_state.get("form_error"):
                    st.error(st.session_state["form_error"])


def render_result(models, metadata):
    result = st.session_state["result"]
    name, probability = result["model"], result["probability"]
    # Sessions opened before thresholds were saved used the original 0.5 cutoff.
    threshold = result.get("threshold", 0.5)
    category = "At Risk" if probability >= threshold else "Not At Risk"
    student = pd.DataFrame([result["values"]], columns=FEATURES)
    st.header("Profile estimate")
    if result.get("student_name"):
        st.text(f"Profile: {result['student_name']}")
    st.caption(f"Based on your submitted profile · {name.replace('_', ' ').title()}")
    with st.container(border=True, key="result-card"):
        left, right = st.columns(2)
        left.metric("Predicted risk category", category)
        right.metric("Model score", f"{probability:.1%}")
        st.caption(f"The model flags scores at or above {threshold:.0%}. Its target is a final mathematics grade below 10/20.")
        st.caption("This model score is uncalibrated. Its accuracy for individual students in other schools is unknown.")
    unsupported = [LABELS[key] for key in result.get("unsupported_features", [])]
    if unsupported:
        st.warning("Outside the model's training range: " + ", ".join(unsupported) + ". This estimate may be less reliable.")
    left, right = st.columns(2)
    left.button("Edit student profile", on_click=edit_profile, width="stretch", type="primary", key="edit_profile")
    right.button("Start a new assessment", on_click=initialize_profile, width="stretch", key="new_profile")
    if result["run_id"] != metadata["run_id"]:
        st.warning("The trained artifacts have changed since this estimate. Edit and resubmit the profile to update it.")
        return
    st.subheader("What shaped this estimate?")
    st.caption("These are associations in the fitted model. They do not identify causes or show which interventions will help.")
    if name == "logistic_regression":
        contributions, reference = logistic_local_explanation(models[name], student, metadata)
        table = contributions.rename("Contribution").reset_index().rename(columns={"feature": "Feature"})
        table["Feature"] = table["Feature"].map(LABELS)
        shown = table.head(6).copy()
        shown["Direction"] = shown.Contribution.map(lambda value: "Raises estimate" if value > 0 else "Lowers estimate" if value < 0 else "No change")
        st.write("The largest contributions compare this profile with the average transformed training profile.")
        st.dataframe(shown[["Feature", "Direction", "Contribution"]], hide_index=True, width="stretch",
                     column_config={"Contribution": st.column_config.NumberColumn("Log-odds contribution", format="%+.3f")})
        with st.expander("See all contributions and the calculation"):
            st.dataframe(table, hide_index=True, width="stretch",
                         column_config={"Contribution": st.column_config.NumberColumn(format="%+.4f")})
            st.caption(f"Reference log-odds: {reference:.3f}. Add all contributions to reconstruct the model's log-odds. "
                       "Positive contributions raise modeled risk; negative contributions lower it. The reference is a mathematical average, not an actual student.")
    else:
        path, samples = tree_local_explanation(models[name], student)
        if path:
            friendly = pd.DataFrame([{"Step": i+1, "Model condition": friendly_tree_feature(item["feature"]),
                                       "Observed value": item["value"], "Rule followed": f"{item['comparison']} {item['threshold']:g}"}
                                      for i, item in enumerate(path)])
            st.write("The decision tree followed these conditions for the submitted profile.")
            st.dataframe(friendly, hide_index=True, width="stretch")
        else:
            st.write("The fitted tree makes no splits; all profiles reach the same leaf.")
        st.caption(f"The final leaf contains {samples} training students. Category indicators are 0 (absent) or 1 (present). "
                   "The estimated probability may use class-weighted proportions, rather than an observed risk rate.")
    with st.expander("View the submitted student profile"):
        st.dataframe(review_table(result["values"], result.get("student_name")), hide_index=True, width="stretch")


def research_details(metadata, root):
    with st.expander("Research details & model performance"):
        st.markdown("**Scope and limitations**")
        st.write("This is a retrospective, grade-free prototype based on 395 students from two Portuguese schools. "
                 "Feature timestamps are unavailable; total absences and other fields may span the year. "
                 "Excluding grades alone does not establish early-warning validity. Sensitive attributes and subgroup fairness require assessment before any use in decisions.")
        try:
            scores = read_metrics(root, metadata)
            rows = []
            labels = {"logistic_regression": "Logistic regression", "decision_tree": "Decision tree",
                      "dummy_majority": "Majority class", "dummy_always_at_risk": "Always At Risk"}
            for key, label in labels.items():
                metrics = scores[key]
                (_, fp), (fn, tp) = metrics["confusion_matrix"]
                rows.append({"model": label, "Flagged": tp + fp, "Failures found": tp, "Missed": fn,
                             **{m: metrics[m] for m in ("precision", "recall", "f1", "f2", "roc_auc", "accuracy")}})
        except (OSError, ValueError, KeyError, TypeError):
            st.warning("Held-out evaluation is unavailable for this run.")
        else:
            summary = pd.DataFrame(rows)
            st.dataframe(summary, hide_index=True, width="stretch", column_config={
                "model": "Model", **{key: st.column_config.NumberColumn(label, format="%.3f") for key, label in
                [("precision", "At Risk precision"), ("recall", "At Risk recall"), ("f1", "At Risk F1"), ("f2", "At Risk F2"), ("roc_auc", "ROC-AUC"), ("accuracy", "Accuracy")]}})
            st.caption("Flagged counts every positive prediction. Failures found and missed use the observed final grades.")
        st.caption(f"{metadata['split']['train_size']} training / {metadata['split']['test_size']} test students. "
                   "Five-fold stratified training-only cross-validation. Default model selected by F2 to emphasize recall. "
                   f"Run: {metadata['run_id']}.")
        st.markdown("Dataset: [Cortez (2008), UCI Student Performance](https://doi.org/10.24432/C5TG7T). "
                    "Conceptual reference: [Ewais et al. (2026)](https://doi.org/10.1038/s41598-026-48426-1). "
                    "The paper's separate institutional dataset was not used.")


header()
artifact_root = Path(os.environ.get("STUDENTLENS_RUN", ROOT)).resolve()
try:
    models, metadata = load_artifacts(artifact_root, artifact_signature(artifact_root))
except Exception as error:
    st.error(f"Could not load the trained models: {error}")
    st.stop()
if "profile" not in st.session_state:
    initialize_profile()

with st.expander("Model settings"):
    names = list(models)
    selected = st.radio("Prediction model", names, index=names.index(metadata["selected_model"]),
                        format_func=lambda name: name.replace("_", " ").title(), key="model", horizontal=True)
    st.caption("The default was chosen using training-only cross-validation. Model changes apply to your next estimate; an existing result keeps its original model.")

if st.session_state["page"] == "result":
    render_result(models, metadata)
else:
    render_profile(models, metadata)
research_details(metadata, artifact_root)
