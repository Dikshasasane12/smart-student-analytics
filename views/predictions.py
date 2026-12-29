from datetime import date

import streamlit as st

from services import prediction_service as prediction
from services import records_service as records
from services.marks_service import class_subject_options
from services.report_service import enrollment_options

if st.session_state["user"]["role"] != "Admin":
    st.error("Only an admin can open this page.")
    st.stop()

st.title("Performance prediction")
st.warning("Educational estimate from a model trained on synthetic data. "
           "It is not a verified real-world result.")

bundle = prediction.load_model()
if bundle is None:
    st.info("Train the model first: python -m ml.train_model")
    st.stop()

FIELDS = {
    "previous_exam_score": "Previous exam score",
    "attendance_pct": "Attendance %",
    "assignment_completion_pct": "Assignment completion %",
    "previous_semester_avg": "Previous semester average",
    "practice_test_avg": "Practice test average",
    "previous_subject_score": "Previous score in this subject",
}

students = enrollment_options()
if not students:
    st.info("Enroll a student first.")
    st.stop()

student_box, subject_box, date_box = st.columns(3)
enrollment_id = student_box.selectbox("Student", list(students), format_func=students.get)
subjects = records.subjects_for(enrollment_id, class_subject_options())
if not subjects:
    st.info("Assign a subject to this student's class first.")
    st.stop()
subject_id = subject_box.selectbox("Subject", list(subjects), format_func=subjects.get)
before = date_box.date_input("Use records before", value=date.today())

found = records.features(enrollment_id, subject_id, before)
missing = [label for key, label in FIELDS.items() if found[key] is None]
if missing:
    st.info("No records for: " + ", ".join(missing) + ". Check the 60 filled in for these.")

# The key changes with the selection, so the boxes refill.
key_part = f"{enrollment_id}_{subject_id}_{before}"
with st.form(f"predict_{key_part}"):
    columns = st.columns(2)
    values = {}
    for i, (key, label) in enumerate(FIELDS.items()):
        start = 60.0 if found[key] is None else float(found[key])
        values[key] = columns[i % 2].number_input(
            label, 0.0, 100.0, start, step=1.0, key=f"{key}_{key_part}")
    submitted = st.form_submit_button("Predict score", type="primary")
if submitted:
    score, letter = prediction.predict(bundle, values)
    first, second = st.columns(2)
    first.metric("Predicted score", f"{score} / 100", border=True)
    second.metric("Estimated grade", letter, border=True)

    st.subheader("Suggestions")
    for tip in prediction.suggestions(values, score):
        st.write(f"- {tip}")
    st.caption("These come from simple rules, not from a chatbot or the model.")

with st.expander("About this model"):
    st.write(f"Model: {bundle['name']}. Test RMSE: {bundle['metrics']['RMSE']:.2f}, "
             f"R²: {bundle['metrics']['R2']:.2f}.")
    st.bar_chart(prediction.importance(bundle), horizontal=True)
    st.caption("Bigger bars mean the model relies more on that input. Related inputs "
               "share weight, and this does not show cause.")