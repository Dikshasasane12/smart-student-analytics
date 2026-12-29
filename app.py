"""Entry point: run with `python -m streamlit run app.py`."""
from pathlib import Path
from services import settings_service
import streamlit as st

from config.settings import APP_NAME, BASE_DIR
from services.auth import authenticate

st.set_page_config(page_title=APP_NAME, page_icon=":material/school:", layout="wide")
st.html(Path(BASE_DIR / "assets" / "style.css"))


def login_page() -> None:
    _, middle, _ = st.columns([1, 1.3, 1])
    with middle:
        st.title(APP_NAME)
        st.write("Sign in to manage students and academic records.")
        with st.form("login"):
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            submitted = st.form_submit_button("Log in", type="primary", width="stretch")

        if submitted:
            user = authenticate(username.strip(), password)
            if user:
                st.session_state["user"] = user
                st.rerun()
            st.error("Wrong username or password.")


def logout_page() -> None:
    del st.session_state["user"]
    st.rerun()


def page(file: str, title: str, icon: str):
    return st.Page(f"views/{file}.py", title=title, icon=f":material/{icon}:",
                   default=file == "dashboard")

settings_service.apply(settings_service.load())

# Sign out anyone whose account has been deactivated.
if "user" in st.session_state and not settings_service.is_active(
        st.session_state["user"]["username"]):
    del st.session_state["user"]
if "user" in st.session_state:
    user = st.session_state["user"]
    pages = [page("dashboard", "Dashboard", "dashboard")]
    marks_pages = [page("marks", "Marks", "edit_note"),
                   page("attendance", "Attendance", "event_available"),
                   page("assignments", "Assignments", "assignment")]
    if user["role"] == "Admin":
        pages += [page("students", "Students", "group"),
                  page("student_tools", "Profiles and CSV", "badge"),
                  page("teachers", "Teachers", "badge"),
                  page("academics", "Classes and subjects", "menu_book"),
                  page("manage", "Edit or delete", "edit"),
                  *marks_pages,
                  page("analytics", "Analytics", "monitoring"),
                  page("predictions", "Predictions", "trending_up"),
                  page("support", "Academic support", "support"),
                  page("reports", "Reports", "picture_as_pdf"),
                  page("settings", "Settings", "settings")]
    else:
        pages += marks_pages
    pages.append(st.Page(logout_page, title="Log out", icon=":material/logout:"))
    st.sidebar.caption(f"Signed in as {user['username']} ({user['role']})")
else:
    pages = [st.Page(login_page, title="Log in")]

st.navigation(pages).run()