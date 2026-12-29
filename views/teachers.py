import streamlit as st

from services import teacher_service as teachers
from services.marks_service import class_subject_options

if st.session_state["user"]["role"] != "Admin":
    st.error("Only an admin can open this page.")
    st.stop()

st.title("Teachers")

with st.form("teacher", clear_on_submit=True):
    name = st.text_input("Full name", max_chars=100)
    username = st.text_input("Username", max_chars=50)
    password = st.text_input("Password", type="password")
    if st.form_submit_button("Create teacher", type="primary"):
        error = teachers.create_teacher(name, username, password)
        if error:
            st.error(error)
        else:
            st.success("Teacher created.")

st.subheader("Assign a subject")
subjects = class_subject_options()
people = teachers.teacher_options()
if not (subjects and people):
    st.info("Create a teacher and assign a subject to a class first.")
else:
    with st.form("assign_teacher"):
        subject_id = st.selectbox("Class and subject", list(subjects),
                                  format_func=subjects.get)
        teacher_id = st.selectbox("Teacher", list(people), format_func=people.get)
        if st.form_submit_button("Assign teacher"):
            teachers.assign_teacher(subject_id, teacher_id)
            st.success("Teacher assigned.")