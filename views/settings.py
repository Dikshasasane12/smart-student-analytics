import streamlit as st

from services import settings_service as settings

if st.session_state["user"]["role"] != "Admin":
    st.error("Only an admin can open this page.")
    st.stop()

st.title("Settings")
if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))


def finish(error: str | None, message: str) -> None:
    if error:
        st.error(error)
    else:
        st.session_state["flash"] = message
        st.rerun()


limits_tab, users_tab = st.tabs(["Grades and attendance", "Users"])

with limits_tab:
    current = settings.load()
    with st.form("limits"):
        values = {g: st.number_input(f"Minimum % for grade {g}", 0, 100, current[g])
                  for g in ["O", "A+", "A", "B+", "B"]}
        values["attendance"] = st.number_input("Low attendance below (%)", 0, 100,
                                               current["attendance"])
        if st.form_submit_button("Save settings", type="primary"):
            finish(settings.save(values), "Settings saved.")
    st.caption("Passing marks are set for each subject when you assign it.")

with users_tab:
    accounts = settings.users()
    username = st.selectbox("User", list(accounts))
    active = accounts[username]
    st.write("Status:", "Active" if active else "Inactive")

    if st.button("Deactivate" if active else "Activate"):
        finish(settings.set_active(username, not active,
                                   st.session_state["user"]["username"]),
               "User updated.")

    with st.form("password", clear_on_submit=True):
        password = st.text_input("New password", type="password")
        if st.form_submit_button("Reset password"):
            finish(settings.reset_password(username, password), "Password changed.")