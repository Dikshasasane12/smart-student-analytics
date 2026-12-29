from datetime import date

import pandas as pd
import streamlit as st

from services import assignment_service as work
from services.marks_service import class_subject_options
from services.teacher_service import allowed_subjects

st.title("Assignments and practice tests")
if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))

subjects = allowed_subjects(st.session_state["user"], class_subject_options())
if not subjects:
    st.info("No subjects are available to you yet.")
    st.stop()

subject_id = st.selectbox("Class and subject", list(subjects), format_func=subjects.get)
students = work.students_for(subject_id)
assignment_tab, practice_tab = st.tabs(["Assignments", "Practice tests"])


def done(message: str) -> None:
    st.session_state["flash"] = message
    st.rerun()


with assignment_tab:
    with st.form("new_assignment", clear_on_submit=True):
        title = st.text_input("New assignment title", max_chars=80)
        due = st.date_input("Due date")
        if st.form_submit_button("Add assignment"):
            error = work.add_assignment(subject_id, title, due)
            if error:
                st.error(error)
            else:
                done("Assignment added.")

    assignments = work.assignment_options(subject_id)
    if assignments and students:
        chosen = st.selectbox("Assignment", list(assignments), format_func=assignments.get)
        submitted = work.submitted_ids(chosen)
        table = pd.DataFrame(students).set_index("enrollment_id")
        table["Submitted"] = [i in submitted for i in table.index]
        edited = st.data_editor(table, key=f"sub_{chosen}", hide_index=True,
                                width="stretch", disabled=["Roll", "Student"])
        if st.button("Save submissions", type="primary"):
            work.save_submissions(chosen, {int(i): bool(v)
                                           for i, v in edited["Submitted"].items()})
            done("Submissions saved.")
    else:
        st.info("Add an assignment and enroll students to record submissions.")

with practice_tab:
    if not students:
        st.info("No students are enrolled in this class.")
    else:
        day = st.date_input("Test date", max_value=date.today())
        saved = work.practice_on(subject_id, day)
        table = pd.DataFrame(students).set_index("enrollment_id")
        table["Score"] = pd.Series([saved.get(i) for i in table.index],
                                   index=table.index, dtype="float")
        edited = st.data_editor(
            table, key=f"pr_{subject_id}_{day}", hide_index=True, width="stretch",
            disabled=["Roll", "Student"],
            column_config={"Score": st.column_config.NumberColumn(
                "Score (out of 100)", min_value=0, max_value=100)})
        if st.button("Save practice scores", type="primary"):
            scores = {int(i): float(v) for i, v in edited["Score"].items() if pd.notna(v)}
            error = work.save_practice(subject_id, day, scores)
            if error:
                st.error(error)
            else:
                done("Practice scores saved.")