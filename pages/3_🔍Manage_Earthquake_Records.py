import pandas as pd
import streamlit as st

from app_model.db import connect_database
from app_model.records import add_record, delete_record, get_all_records, get_columns, update_record
from app_model.session import require_login

st.set_page_config(page_title="Manage Earthquake Records", layout="wide")
require_login()

st.title("🔍Manage Earthquake Records")
conn = connect_database()

df = get_all_records(conn)
if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

columns = get_columns(conn)
is_number = {c: pd.api.types.is_numeric_dtype(df[c]) for c in columns}


# i added a validation check to reject incorrect time
def valid_earthquake_time(value):
    time_format = "%Y-%m-%d %H:%M:%S"
    try:
        parsed_time = pd.to_datetime(value, format=time_format)
        return parsed_time.strftime(time_format) == value
    except ValueError:
        return False

add_tab, edit_tab, delete_tab = st.tabs(["Add a row", "Edit a value", "Delete a row"])

with add_tab:
    with st.form("add_form"):
        values = {}
        for column in columns:
            if is_number[column]:
                values[column] = st.number_input(column, value=0.0)
            else:
                values[column] = st.text_input(column)
        if st.form_submit_button("Add row"): ######
            if not valid_earthquake_time(values["time"]):
                st.error("Enter the date and time as YYYY-MM-DD HH:MM:SS.")
            elif values["tsunami"] not in [0, 1]:
                st.error("Enter 0 for unflagged or 1 for flagged.")
            else:
                add_record(conn, values)
                st.success("Row added.") # i added a security check to make sure the add section only accepts 1 or 0.
                # the alignment was off a bit but i foxed it
            
with edit_tab:
    row_id = st.number_input("row_id (shown on the Data page)", min_value=1, step=1, key="edit_id")
    column = st.selectbox("Column to change", columns, key="edit_col")
    format_hints = {
        "time": " Write in this format---YYYY-MM-DD HH:MM:SS",
        "place": " Write in this format---location text",
        "mag": "Write in this format---number, like: 5.2",
        "mag_type": "Write in this format---magnitude type, like: mb",
        "depth_km": "Write in this format---depth in km, like: 12.5",
        "significance": "Write in this format---whole number, like: 300",
        "tsunami": "Write in this format---either (0 for unflagged)or (1 for flagged)",
    }
    hint = format_hints.get(column, "enter a value")
    label = f"New value ({hint})"
    if is_number[column]:
        new_value = st.number_input(label, value=0.0, key="edit_number")
    else:
        new_value = st.text_input(label, key="edit_text")
    if st.button("Save change"):
        if column == "time" and not valid_earthquake_time(new_value):
            st.error("Enter the date and time as YYYY-MM-DD HH:MM:SS.")
        elif column == "tsunami" and new_value not in [0, 1]:
            st.error("Enter 0 for unflagged or 1 for flagged.") # i also added the security feature here.
        elif update_record(conn, int(row_id), column, new_value):
            st.success("Updated.")
        else:
            st.error("A row with that Id does not exist")

with delete_tab:
    delete_id = st.number_input("row_id of the row to delete", min_value=1, step=1, key="delete_id")
    sure = st.checkbox("Yes, delete it for good")
    if st.button("Delete row", disabled=not sure):
        if delete_record(conn, int(delete_id)):
            st.success("Deleted.")
        else:
            st.error("No row has that id.")

conn.close()
