import streamlit as st

from services import academic_service as academics

if st.session_state["user"]["role"] != "Admin":
    st.error("Only an admin can open this page.")
    st.stop()

st.title("Classes and subjects")
if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))


def finish(error: str | None, message: str) -> None:
    if error:
        st.error(error)
    else:
        st.session_state["flash"] = message
        st.rerun()


setup_tab, subject_tab, enroll_tab = st.tabs(
    ["1. Setup", "2. Assign subject", "3. Enroll student"])

with setup_tab:
    with st.form("year", clear_on_submit=True):
        year = st.text_input("Academic year", placeholder="2026-27")
        if st.form_submit_button("Add year"):
            finish(academics.add_year(year), "Year added.")
    with st.form("class", clear_on_submit=True):
        class_name = st.text_input("Class", placeholder="FY CS", max_chars=30)
        section = st.text_input("Section", placeholder="A", max_chars=5)
        if st.form_submit_button("Add class"):
            finish(academics.add_class(class_name, section), "Class added.")
    with st.form("subject", clear_on_submit=True):
        subject = st.text_input("Subject", placeholder="Python", max_chars=60)
        if st.form_submit_button("Add subject"):
            finish(academics.add_subject(subject), "Subject added.")

data = academics.options()


def pick(label: str, key: str, group: str) -> int:
    return st.selectbox(label, list(data[group]), key=key,
                        format_func=data[group].get)


with subject_tab:
    if not (data["years"] and data["classes"] and data["subjects"]):
        st.info("Add a year, a class and a subject in Setup first.")
    else:
        with st.form("assign"):
            year_id = pick("Year", "a_year", "years")
            class_id = pick("Class", "a_class", "classes")
            subject_id = pick("Subject", "a_subject", "subjects")
            max_marks = st.number_input("Maximum marks", 1, 1000, 100)
            passing = st.number_input("Passing marks", 1, 1000, 40)
            if st.form_submit_button("Assign subject", type="primary"):
                finish(academics.assign_subject(class_id, subject_id, year_id,
                                                max_marks, passing), "Subject assigned.")

with enroll_tab:
    if not (data["years"] and data["classes"] and data["students"]):
        st.info("Add a year, a class and an active student first.")
    else:
        with st.form("enroll"):
            student_id = pick("Student", "e_student", "students")
            year_id = pick("Year", "e_year", "years")
            class_id = pick("Class", "e_class", "classes")
            roll = st.number_input("Roll number", 1, 10000, 1)
            if st.form_submit_button("Enroll student", type="primary"):
                finish(academics.enroll(student_id, class_id, year_id, roll),
                       "Student enrolled.")
    enrollments = academics.list_enrollments()
    if enrollments:
        st.dataframe(enrollments, hide_index=True, width="stretch")
