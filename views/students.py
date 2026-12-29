from datetime import date

import streamlit as st

from services.student_service import (add_student, delete_student,
                                      list_students, update_student)

if st.session_state["user"]["role"] != "Admin":
    st.error("Only an admin can open this page.")
    st.stop()

st.title("Students")
if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))

view_tab, add_tab, edit_tab = st.tabs(["All students", "Add student", "Edit or delete"])

with view_tab:
    search = st.text_input("Search by ID or name")
    students = list_students(search)
    if students:
        pages = (len(students) - 1) // 10 + 1
        number = st.number_input("Page", 1, pages, 1, key=f"page_{search}_{pages}")
        start = (number - 1) * 10
        st.dataframe(students[start:start + 10], hide_index=True, width="stretch")
        st.caption(f"Page {number} of {pages}. Total students: {len(students)}.")
    else:
        st.info("No students found.")

with add_tab:
    with st.form("add_student"):
        code = st.text_input("Student ID", max_chars=20)
        name = st.text_input("Full name", max_chars=100)
        email = st.text_input("Email", max_chars=100)
        phone = st.text_input("Phone", max_chars=10)
        dob = st.date_input("Date of birth", value=date(2006, 1, 1),
                            min_value=date(1970, 1, 1), max_value=date.today())
        saved = st.form_submit_button("Save student", type="primary")

    if saved:
        error = add_student(code, name, email, phone, dob)
        if error:
            st.error(error)
        else:
            st.session_state["flash"] = "Student saved."
            st.rerun()

with edit_tab:
    by_code = {s["Student ID"]: s for s in list_students()}
    if not by_code:
        st.info("Add a student first.")
    else:
        selected = st.selectbox("Choose a student", list(by_code),
                                format_func=lambda c: f"{c} - {by_code[c]['Name']}")
        current = by_code[selected]

        # Keys include the ID so the fields refresh when the student changes.
        with st.form(f"edit_{selected}"):
            new_name = st.text_input("Full name", current["Name"], key=f"n_{selected}")
            new_email = st.text_input("Email", current["Email"], key=f"e_{selected}")
            new_phone = st.text_input("Phone", current["Phone"], key=f"p_{selected}")
            new_dob = st.date_input("Date of birth", current["Date of birth"],
                                    min_value=date(1970, 1, 1), key=f"d_{selected}")
            statuses = ["Active", "Inactive"]
            new_status = st.selectbox("Status", statuses,
                                      index=statuses.index(current["Status"]),
                                      key=f"s_{selected}")
            updated = st.form_submit_button("Save changes", type="primary")

        if updated:
            error = update_student(selected, new_name, new_email, new_phone,
                                   new_dob, new_status)
            if error:
                st.error(error)
            else:
                st.session_state["flash"] = "Changes saved."
                st.rerun()

        confirm = st.checkbox(f"Yes, permanently delete {selected}",
                              key=f"c_{selected}")
        if st.button("Delete student", disabled=not confirm):
            error = delete_student(selected)
            if error:
                st.error(error)
            else:
                st.session_state["flash"] = "Student deleted."
                st.rerun()