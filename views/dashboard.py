import plotly.express as px
import streamlit as st

from services.analytics_service import marks_frame
from services.student_service import list_students

user = st.session_state["user"]
st.title("Dashboard")
st.write(f"Welcome back, {user['username']}.")

if user["role"] != "Admin":
    st.info("Your class reports will appear here once classes are assigned.")
    st.stop()

students = list_students()
active = sum(s["Status"] == "Active" for s in students)

first, second = st.columns(2)
first.metric("Total students", len(students), border=True)
second.metric("Active students", active, border=True)

st.subheader("Academic performance")
marks = marks_frame()
if marks.empty:
    st.info("Enter marks to see performance charts.")
    st.stop()

year_box, class_box = st.columns(2)
year = year_box.selectbox("Academic year", sorted(marks["Year"].unique(), reverse=True))
marks = marks[marks["Year"] == year]
marks = marks.assign(Group=marks["Class"] + " - " + marks["Section"])
group = class_box.selectbox("Class and section", ["All"] + sorted(marks["Group"].unique()))
if group != "All":
    marks = marks[marks["Group"] == group]

average_card, pass_card = st.columns(2)
average_card.metric("Average score", f"{marks['Percentage'].mean():.1f}%", border=True)
pass_card.metric("Pass rate (exam entries)", f"{marks['Passed'].mean() * 100:.1f}%",
                 border=True)

left, right = st.columns([3, 2])

with left:
    averages = marks.groupby("Subject", as_index=False)["Percentage"].mean()
    bar = px.bar(averages, x="Subject", y="Percentage", title="Average by subject",
                 range_y=[0, 100], text_auto=".1f",
                 color_discrete_sequence=["#2B4BC7"])
    st.plotly_chart(bar)
    st.caption("Average percentage of all entered marks for each subject.")

with right:
    results = marks["Passed"].map({True: "Pass", False: "Fail"}).value_counts()
    donut = px.pie(names=results.index, values=results.values, hole=0.6,
                   title="Pass and fail", color=results.index,
                   color_discrete_map={"Pass": "#2B4BC7", "Fail": "#D9534F"})
    st.plotly_chart(donut)
    st.caption("Each mark counts once, so one student can appear several times.")