import pandas as pd
import streamlit as st

from services import report_service as reports

if st.session_state["user"]["role"] != "Admin":
    st.error("Only an admin can open this page.")
    st.stop()

st.title("Report cards")

options = reports.enrollment_options()
if not options:
    st.info("Enroll a student first.")
    st.stop()

enrollment_id = st.selectbox("Student", list(options), format_func=options.get)
card = reports.report_card(enrollment_id)

first, second, third = st.columns(3)
first.metric("Class", card["class"], border=True)
second.metric("Roll number", card["roll"], border=True)
third.metric("Attendance", card["attendance"], border=True)

table = pd.DataFrame(card["marks"])
if table.empty:
    st.info("No marks entered yet.")
else:
    st.dataframe(table, hide_index=True, width="stretch")

left, right = st.columns(2)
left.download_button("Download PDF", reports.report_pdf(card),
                     f"report_{enrollment_id}.pdf", "application/pdf", type="primary")
right.download_button("Download CSV", table.to_csv(index=False),
                      f"marks_{enrollment_id}.csv", "text/csv",
                      disabled=table.empty)