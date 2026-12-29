import pandas as pd
import streamlit as st

from services import import_service, report_service
from services.student_service import list_students

if st.session_state["user"]["role"] != "Admin":
    st.error("Only an admin can open this page.")
    st.stop()

st.title("Student profiles and CSV")
profile_tab, import_tab, export_tab = st.tabs(["Profile", "Import", "Export"])

with profile_tab:
    students = {s["Student ID"]: s for s in list_students()}
    if not students:
        st.info("No students yet.")
    else:
        code = st.selectbox("Student", list(students),
                            format_func=lambda c: f"{c} - {students[c]['Name']}")
        for label, value in students[code].items():
            st.write(f"**{label}:**", str(value))
        enrollments = {i: text for i, text in report_service.enrollment_options().items()
                       if f"| {code} - " in text}
        for enrollment_id in enrollments:
            card = report_service.report_card(enrollment_id)
            st.subheader(f"{card['year']}: {card['class']}, roll {card['roll']}")
            st.write(f"Attendance: {card['attendance']}")
            if card["marks"]:
                st.dataframe(pd.DataFrame(card["marks"]), hide_index=True, width="stretch")

with import_tab:
    template = ",".join(import_service.COLUMNS) + "\nS101,Test Student,s101@example.com,9000000101,2006-05-20\n"
    st.download_button("Download sample CSV", template, "students_sample.csv", "text/csv")
    upload = st.file_uploader("Choose a CSV file", type="csv")
    if upload and st.button("Import students", type="primary"):
        upload.seek(0)
        added, errors = import_service.import_students(upload)
        st.success(f"{added} students added.")
        if errors:
            st.warning("Some rows were skipped:")
            st.dataframe({"Problem": errors}, hide_index=True, width="stretch")

with export_tab:
    st.download_button("Download all students", import_service.export_csv(),
                       "students.csv", "text/csv")