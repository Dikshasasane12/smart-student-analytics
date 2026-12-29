import pandas as pd
import plotly.express as px
import streamlit as st

from services import attendance_service
from services import class_report_service as reports

if st.session_state["user"]["role"] != "Admin":
    st.error("Only an admin can open this page.")
    st.stop()

st.title("Class analytics")
groups = attendance_service.group_options()
if not groups:
    st.info("Enroll students in a class first.")
    st.stop()

group = st.selectbox("Class", list(groups), format_func=groups.get)
marks = reports.class_marks(*group)
if marks.empty:
    st.info("Enter marks for this class to see analytics.")
    st.stop()

first, second, third, fourth = st.columns(4)
first.metric("Average", f"{marks['Percentage'].mean():.1f}%", border=True)
second.metric("Median", f"{marks['Percentage'].median():.1f}%", border=True)
third.metric("Highest", f"{marks['Percentage'].max():.1f}%", border=True)
fourth.metric("Lowest", f"{marks['Percentage'].min():.1f}%", border=True)

st.subheader("Subjects, hardest first")
subjects = reports.subject_summary(marks)
st.dataframe(subjects, hide_index=True, width="stretch")
st.caption("A lower average suggests a subject needs more revision support.")

left, right = st.columns(2)
with left:
    counts = marks["Grade"].value_counts().reindex(
        ["O", "A+", "A", "B+", "B", "C", "F"], fill_value=0)
    st.plotly_chart(px.bar(x=counts.index, y=counts.values, title="Grade distribution",
                           labels={"x": "Grade", "y": "Entries"}))
    st.caption("Each exam entry counts once.")
with right:
    trend = marks.groupby(["Exam", "Subject"], as_index=False, sort=False)["Percentage"].mean()
    st.plotly_chart(px.bar(trend, x="Exam", y="Percentage", color="Subject",
                           barmode="group", title="Examination comparison"))
    st.caption("Average percentage in each examination.")

students = reports.student_summary(*group, marks)
both = students.dropna(subset=["Attendance %", "Average marks %"])
st.subheader("Attendance and marks")
if len(both) < 3:
    st.info("Need attendance and marks for at least 3 students.")
else:
    st.plotly_chart(px.scatter(both, x="Attendance %", y="Average marks %",
                               hover_name="Student"))
    link = both["Attendance %"].corr(both["Average marks %"])
    note = "not available (no variation)" if pd.isna(link) else f"{link:.2f}"
    st.caption(f"Correlation: {note}. This shows a pattern, not proof of cause.")

st.subheader("Class report")
st.dataframe(students, hide_index=True, width="stretch")
st.download_button("Download class report", students.to_csv(index=False),
                   "class_report.csv", "text/csv")
st.download_button("Download subject report", subjects.to_csv(index=False),
                   "subject_report.csv", "text/csv")