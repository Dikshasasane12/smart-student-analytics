from datetime import date

import pandas as pd
import streamlit as st

from services import attendance_service as attendance

from services.teacher_service import allowed_groups
groups = allowed_groups(st.session_state["user"], attendance.group_options())
st.error("Only an admin can open this page.")
st.stop()

st.title("Attendance")
if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))

groups = attendance.group_options()
if not groups:
    st.info("Enroll students in a class first.")
    st.stop()

group = st.selectbox("Class", list(groups), format_func=groups.get)
mark_tab, summary_tab = st.tabs(["Mark attendance", "Summary"])

with mark_tab:
    day = st.date_input("Date", max_value=date.today())
    table = pd.DataFrame(attendance.day_sheet(*group, day)).set_index("enrollment_id")
    table["Status"] = table["Status"].fillna("Present")
    edited = st.data_editor(
        table, key=f"att_{group}_{day}", hide_index=True, width="stretch",
        disabled=["Roll", "Student"],
        column_config={"Status": st.column_config.SelectboxColumn(
            options=attendance.STATUSES, required=True)},
    )
    st.caption("Everyone starts as Present. Change as needed, then save.")

    if st.button("Save attendance", type="primary"):
        statuses = {int(i): s for i, s in edited["Status"].items()}
        error = attendance.save_day(day, statuses)
        if error:
            st.error(error)
        else:
            st.session_state["flash"] = "Attendance saved."
            st.rerun()

with summary_tab:
    report = pd.DataFrame(attendance.summary(*group))
    st.dataframe(report, hide_index=True, width="stretch")
    st.caption(f"Late counts as present. Below {attendance.LOW_ATTENDANCE}% is marked Low.")
    st.download_button("Download CSV", report.to_csv(index=False),
                       "attendance.csv", "text/csv")