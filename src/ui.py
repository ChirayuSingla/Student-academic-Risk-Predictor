"""Presentation helpers; the original UCI feature encoding is preserved."""
from html import escape

import pandas as pd
import streamlit as st

from .config import CATEGORIES, CODE_LABELS, FEATURE_LABELS, FEATURES, RANGES

STEPS = [
    ("Student", "Student & school", "Start with the student's background and school.",
     ["school", "age", "sex", "address", "reason", "traveltime"]),
    ("Family", "Family & home", "Describe the student's home environment and family support.",
     ["famsize", "Pstatus", "guardian", "Medu", "Fedu", "Mjob", "Fjob", "famsup", "nursery", "internet", "famrel"]),
    ("Study", "Study & support", "Add study habits, previous failures, and attendance information.",
     ["studytime", "failures", "schoolsup", "paid", "activities", "higher", "absences"]),
    ("Wellbeing", "Lifestyle & wellbeing", "Use the student's own responses for these sensitive research fields.",
     ["freetime", "goout", "romantic", "Dalc", "Walc", "health"]),
]
LABELS = {**FEATURE_LABELS, "failures": "Previous class failures", "absences": "Recorded school absences",
          "Dalc": "Workday alcohol use", "Walc": "Weekend alcohol use"}
DISPLAY = {
    **CODE_LABELS,
    "Mjob": {"teacher": "Teaching", "health": "Health care", "services": "Public services", "at_home": "At home", "other": "Other"},
    "Fjob": {"teacher": "Teaching", "health": "Health care", "services": "Public services", "at_home": "At home", "other": "Other"},
    "reason": {"home": "Close to home", "reputation": "School reputation", "course": "Course preference", "other": "Other"},
    "famrel": {1: "Very poor", 2: "Poor", 3: "Average", 4: "Good", 5: "Excellent"},
    "health": {1: "Very poor", 2: "Poor", 3: "Fair", 4: "Good", 5: "Very good"},
    "failures": {0: "No previous failures", 1: "1 previous failure", 2: "2 previous failures", 3: "3 previous failures", 4: "Other UCI code (4)"},
    **{name: {1: "Very low", 2: "Low", 3: "Moderate", 4: "High", 5: "Very high"}
       for name in ["freetime", "goout", "Dalc", "Walc"]},
}
HELP = {
    "school": "Trained on these two Portuguese schools only. Applicability to other schools is not established.",
    "age": "The source cohort includes ages 15–22.",
    "sex": "Original UCI categories. Fairness across groups has not been validated.",
    "Medu": "Highest completed level in the original UCI categories.",
    "Fedu": "Highest completed level in the original UCI categories.",
    "failures": "Past class failures, not current-course grades. The CSV observes 0–3; the source documentation also describes code 4.",
    "absences": "Total recorded absences (0–93). Early-cutoff availability is not established; a year-to-date count changes this field's meaning.",
    "Dalc": "Self-reported UCI rating from very low to very high; not a drink count.",
    "Walc": "Self-reported UCI rating from very low to very high; not a drink count.",
    "freetime": "Self-reported amount of free time after school.",
    "goout": "Self-reported frequency of going out with friends.",
}


def display_value(name, value):
    if value is None:
        return "Not entered"
    return str(DISPLAY.get(name, {}).get(value, str(value).replace("_", " ").capitalize()))


def school_code(value):
    """Convert typed school names to the original model's two school codes."""
    normalized = " ".join(value.split()).casefold()
    if not normalized:
        return None
    for code, label in CODE_LABELS["school"].items():
        if normalized in (code.casefold(), label.casefold()):
            return code
    raise ValueError("School must be Gabriel Pereira (GP) or Mousinho da Silveira (MS), "
                     "the two schools supported by the trained models.")


def styles():
    st.html("""<style>
    .stMainBlockContainer { max-width:1060px; padding:3.5rem 2rem 2rem; }
    h1, h2, .context-card h3 { font-family:Georgia,serif; font-weight:500; }
    h1 { line-height:1.1; letter-spacing:-.04em; }
    .masthead { border-bottom:2px solid #294c42; padding-bottom:.4rem;
                color:#315648; font-weight:650; font-size:.9rem; }
    [data-testid="stForm"] { background:#fffefb; border:1px solid #c9c8bb; border-radius:6px; }
    [data-testid="stForm"] button { min-height:44px; }
    .step-list { display:grid; grid-template-columns:repeat(4,minmax(0,1fr)); gap:.5rem;
                 list-style:none; padding:0; margin:.4rem 0 1rem; }
    .step-list li { display:flex; gap:.45rem; align-items:center; padding:.55rem 0;
                    border-top:2px solid #cbc9bd; color:#53594f; font-size:.88rem; }
    .step-list .active { border-color:#275b49; color:#244c3e; font-weight:700; }
    .step-list .done { border-color:#839786; }
    .step-number { font-variant-numeric:tabular-nums; }
    .context-card { padding:.4rem 0 .8rem 1rem; border-left:2px solid #b4bdac; }
    .context-card h3 { font-size:1.2rem; margin:0 0 .55rem; }
    .context-card p { color:#49544c; font-size:.9rem; line-height:1.5; }
    @media(max-width:640px) {
      .stMainBlockContainer { padding:3rem 1rem 1.5rem; }
      .step-list { gap:.25rem; }
      .step-list li { font-size:.75rem; gap:.25rem; }
    }
    </style>""")


def header():
    st.html('<div class="masthead">StudentLens · UCI mathematics cohort</div>')
    st.title("Academic risk field notes")
    st.caption("Explore how two fitted models classify a profile from a retrospective study of 395 students.")


def stepper(step):
    items = []
    for i, (label, _, _, _) in enumerate(STEPS):
        css = "active" if i == step else "done" if i < step else ""
        current = ' aria-current="step"' if i == step else ""
        status = "✓" if i < step else str(i+1)
        items.append(f'<li class="{css}"{current} aria-label="Step {i+1}: {escape(label)}"><span class="step-number" aria-hidden="true">{status}</span>'
                     f'<span>{escape(label)}</span></li>')
    st.html('<nav aria-label="Assessment progress"><ol class="step-list">' + "".join(items) + "</ol></nav>")


def field(name, saved):
    if name == "school":
        return st.text_input(LABELS[name], value=display_value(name, saved) if saved is not None else "",
                             key="school_input", max_chars=100,
                             placeholder="Enter school name or GP / MS",
                             help="Enter Gabriel Pereira (GP) or Mousinho da Silveira (MS). " + HELP[name])
    if name in CATEGORIES:
        options = CATEGORIES[name]
        return st.radio(LABELS[name], options, index=options.index(saved) if saved is not None else None,
                        format_func=lambda value: display_value(name, value), key=name,
                        horizontal=len(options) <= 3, help=HELP.get(name))
    lower, upper = RANGES[name]
    help_text = HELP.get(name, "")
    if name in DISPLAY:
        meanings = "; ".join(f"{code} = {label}" for code, label in DISPLAY[name].items())
        st.number_input(LABELS[name], min_value=lower, max_value=upper, value=saved,
                        step=1, key=name, placeholder=f"Enter a number from {lower} to {upper}",
                        help=help_text or None)
        st.caption(meanings)
    else:
        st.number_input(LABELS[name], min_value=lower, max_value=upper, value=saved,
                        step=1, key=name, placeholder="Enter age in years" if name == "age" else "Enter total absences",
                        help=help_text or None)


def review_table(values, student_name=None):
    rows = [{"Student information": "Profile label", "Your entry": student_name}] if student_name else []
    rows.extend({"Student information": LABELS[name], "Your entry": display_value(name, value)}
                for _, _, _, names in STEPS for name in names if (value := values.get(name)) is not None)
    return pd.DataFrame(rows)


def context_card(completed):
    st.html(f"""<aside class="context-card" aria-label="Profile guide">
    <h3>Profile record</h3>
    <p><strong>{completed} of {len(FEATURES)} inputs saved</strong></p>
    <p>Continue saves this section. Back keeps your edits. Entries stay in this session.</p>
    <p>Use a fictional profile. All three mathematics grades are excluded from the inputs.</p>
    </aside>""")


def friendly_tree_feature(transformed):
    if transformed.startswith("numeric__"):
        return LABELS[transformed.removeprefix("numeric__")]
    encoded = transformed.removeprefix("categorical__")
    for name in sorted(CATEGORIES, key=len, reverse=True):
        if encoded.startswith(name + "_"):
            category = encoded[len(name)+1:]
            return f"{LABELS[name]}: {display_value(name, category)} (indicator)"
    return transformed
