import pandas as pd
import streamlit as st

from services import attendance_service, risk_service

if st.session_state["user"]["role"] != "Admin":
    st.error("Only an admin can open this page.")
    st.stop()

st.title("Academic support")

groups = attendance_service.group_options()
if not groups:
    st.info("Enroll students in a class first.")
    st.stop()

group = st.selectbox("Class", list(groups), format_func=groups.get)
report = pd.DataFrame(risk_service.report(*group))

counts = report["Category"].value_counts()
needs_help = counts.get("Needs support", 0)
urgent = counts.get("Needs immediate academic support", 0)
first, second = st.columns(2)
first.metric("Needs support", int(needs_help), border=True)
second.metric("Needs immediate support", int(urgent), border=True)

chosen = st.multiselect("Show categories", sorted(counts.index),
                        default=sorted(counts.index))
shown = report[report["Category"].isin(chosen)]
st.dataframe(shown, hide_index=True, width="stretch")
st.download_button("Download CSV", shown.to_csv(index=False),
                   "academic_support.csv", "text/csv")
st.caption("This is a rule-based guide to help teachers, not a judgement of a student.")