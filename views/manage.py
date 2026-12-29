import streamlit as st

from services import manage_service as manage

if st.session_state["user"]["role"] != "Admin":
    st.error("Only an admin can open this page.")
    st.stop()

st.title("Edit or delete")
if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))

kind = st.radio("What do you want to change?", list(manage.MODELS), horizontal=True)
options = manage.options(kind)
if not options:
    st.info("Nothing to edit yet.")
    st.stop()

row_id = st.selectbox(kind, list(options), format_func=options.get, key=f"row_{kind}")


def finish(error: str | None, message: str) -> None:
    if error:
        st.error(error)
    else:
        st.session_state["flash"] = message
        st.rerun()


with st.form(f"rename_{kind}_{row_id}"):
    name = st.text_input("Name", manage.get_name(kind, row_id), key=f"name_{kind}_{row_id}")
    if st.form_submit_button("Save name", type="primary"):
        finish(manage.rename(kind, row_id, name), "Name updated.")

confirm = st.checkbox("Yes, delete this permanently", key=f"ok_{kind}_{row_id}")
if st.button("Delete", disabled=not confirm):
    finish(manage.delete(kind, row_id), f"{kind} deleted.")