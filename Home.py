
import streamlit as st

from app_model.db import DB_PATH, connect_database
from app_model.records import load_csv
# i added this based on the requirements from 04-Deploying check list example from deployment checklist.
from app_model.schema import create_user_table
from app_model.session import init_session, log_in, log_out
from app_model.users import get_user, login_user, register_user

st.set_page_config(page_title="CST1510 Data App", layout="wide")
st.html("""<style>
        [data-testid="stMainBlockContainer"]
        {zoom: 1.5;
        padding-top: 8rem;
        padding-bottom: 1.5rem;}
</style>
""")

init_session()

conn = connect_database()
create_user_table(conn)
if conn.execute("PRAGMA table_info(records)").fetchone() is None:
    load_csv(conn, DB_PATH.with_name("raw.csv"))
    #If the records table is missing when the app starts, this code creates it and loads the earthquake data from raw.csv into SQLite.

if st.session_state["logged_in"]:
    username= st.session_state["username"]
    st.title(f":green[Welcome, {username}]",text_alignment="center")
    st.write(
        "You are now logged in. Select a page from the sidebar to explore the Earthquake Monitoring System.")
    data, earthquake_info = st.columns(2)
    
    data.subheader("📊 Data Set")
    data.info("Browse and search the Data for the Earthquakes")

    earthquake_info.subheader("🪨 Earthquake Info")
    earthquake_info.info("Explore charts of earthquake activity, magnitude, and depth.")
    
    manage, chatbot = st.columns(2)

    manage.subheader("🔍 Manage Earthquake Records")
    manage.info("Add, remove or edit the data set here.")

    chatbot.subheader("🤖 AI Chatbot")
    chatbot.info("Ask questions about the earthquake dataset and get answers back.")

    if st.button("Log out"):
        log_out()
        st.rerun()
else:
    if "auth_form" not in st.session_state:
        st.session_state["auth_form"] = ""
    st.title(":green[Earthquake Monitoring System]", text_alignment="center")

    st.subheader("Access your dashboard", text_alignment="center")
    left, buttons, right = st.columns([2, 1, 2])
    with buttons:
        if st.button("Log in", width="stretch"):
            st.session_state["auth_form"] = "login"
        if st.button("Register", width="stretch"):
            st.session_state["auth_form"] = "register"

    left, form_area, right = st.columns([1, 5, 1])
    with form_area:
        if st.session_state["auth_form"] == "login":
            with st.form("login_form"):
                st.subheader("Log in")
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Log in")
            if submitted:
                ok, message = login_user(conn, username, password)
                if ok:
                    user = get_user(conn, username.strip())
                    log_in(user[1], user[3])          # the username and role stored in the database
                    st.rerun()
                else:
                    st.error(message)

        elif st.session_state["auth_form"] == "register":
            with st.form("register_form"):
                st.subheader("Create an account")
                new_name = st.text_input("Choose a username")
                new_password = st.text_input("Choose a password (8+ characters,least one upper case and a special character)", type="password")
                confirm = st.text_input("Confirm password", type="password")
                st.selectbox("Select role", ["user"])
                registered = st.form_submit_button("Register")
            if registered:
                if new_password != confirm:
                    st.error("The two passwords do not match.")
                else:
                    ok, message = register_user(conn, new_name, new_password)
                    if ok:
                        st.success(message)
                    else:
                        st.error(message)

conn.close()