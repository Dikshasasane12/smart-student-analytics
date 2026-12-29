import pandas as pd
import streamlit as st

from services import marks_service as marks
from services.teacher_service import allowed_subjects
subjects = allowed_subjects(st.session_state["user"], marks.class_subject_options())
st.error("Only an admin can open this page.")
st.stop()

st.title("Examinations and marks")
if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))

subjects = marks.class_subject_options()
if not subjects:
    st.info("Assign a subject to a class first.")
    st.stop()

subject_id = st.selectbox("Class and subject", list(subjects), format_func=subjects.get)

with st.expander("Add examination"):
    with st.form("exam", clear_on_submit=True):
        name = st.text_input("Examination name", placeholder="Midterm", max_chars=50)
        exam_date = st.date_input("Date")
        if st.form_submit_button("Add examination"):
            error = marks.add_exam(subject_id, name, exam_date)
            if error:
                st.error(error)
            else:
                st.session_state["flash"] = "Examination added."
                st.rerun()

exams = marks.exam_options(subject_id)
if not exams:
    st.info("Add an examination to enter marks.")
    st.stop()

exam_id = st.selectbox("Examination", list(exams), format_func=exams.get)
rows, max_marks = marks.mark_sheet(exam_id)
if not rows:
    st.info("No students are enrolled in this class.")
    st.stop()

table = pd.DataFrame(rows).set_index("enrollment_id")
table["Score"] = table["Score"].astype("float")
st.write(f"Maximum marks: {max_marks}. Leave a score empty if not entered yet.")
edited = st.data_editor(
    table, key=f"marks_{exam_id}", hide_index=True, width="stretch",
    disabled=["Roll", "Student", "Percentage", "Grade"],
    column_config={"Score": st.column_config.NumberColumn(
        min_value=0, max_value=max_marks)},
)

if st.button("Save marks", type="primary"):
    scores = {int(i): float(s) for i, s in edited["Score"].items() if pd.notna(s)}
    error = marks.save_marks(exam_id, scores)
    if error:
        st.error(error)
    else:
        st.session_state["flash"] = "Marks saved."
        st.rerun()