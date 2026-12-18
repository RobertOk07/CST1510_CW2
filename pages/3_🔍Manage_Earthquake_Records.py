import random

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
    time_examples = list(df["time"].dropna().unique()[:5])
    time_choice = st.selectbox("Time", time_examples + ["Enter a different time"])
    if time_choice == "Enter a different time":
        time_choice = st.text_input("Time (YYYY-MM-DD HH:MM:SS)").strip()

    if "add_place_examples" not in st.session_state:
        available_places = [place for place in df["place"].dropna().unique() if place.strip()]
        place_examples = []
        for _ in range(min(10, len(available_places))):
            place = random.choice(available_places)
            place_examples.append(place)
            available_places.remove(place)
        st.session_state["add_place_examples"] = place_examples

    place_choice = st.selectbox(
        "Place", st.session_state["add_place_examples"] + ["Enter a different place"]
    )
    if place_choice == "Enter a different place":
        place_choice = st.text_input("Place name").strip()

    magnitude = st.number_input("Magnitude", value=0.0)
    magnitude_types = sorted(code for code in df["mag_type"].dropna().unique() if code.strip())
    if magnitude_types:
        magnitude_type = st.selectbox("Magnitude type", magnitude_types)
    else:
        magnitude_type = st.text_input("Magnitude type").strip()

    depth_text = st.text_input("Depth (km)")
    significance_text = st.text_input("Significance (whole number)")
    tsunami = st.text_input("Tsunami (0 or 1)").strip()

    if st.button("Add row"): ######
        if not valid_earthquake_time(time_choice):
            st.error("Enter the date and time as YYYY-MM-DD HH:MM:SS.")
        elif not place_choice or not magnitude_type:
            st.error("Enter a place and a magnitude type.")
        elif tsunami not in ["0", "1"]:
            st.error("Enter 0 for unflagged or 1 for flagged.")
        else:
            try:
                depth = float(depth_text)
                significance = int(significance_text)
                if not abs(depth) < float("inf"):
                    raise ValueError
                values = {
                    "time": time_choice,
                    "place": place_choice,
                    "mag": magnitude,
                    "mag_type": magnitude_type,
                    "depth_km": depth,
                    "significance": significance,
                    "tsunami": int(tsunami),
                }
                add_record(conn, values)
            except ValueError:
                st.error("Enter a valid depth in km and number ")
            except OverflowError:
                st.error("Enter a smaller  number for significance.")
            else:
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
        "depth_km": "Write the depth in kilometers as a whole number, like 12",
        "significance": "Write in this format---whole number, like: 300",
        "tsunami": "0 for unflagged or 1 for flagged",
    }
    hint = format_hints.get(column, "enter a value")
    label = f"New value ({hint})"
    whole_number_columns = ["depth_km", "significance", "tsunami"]
    if column in whole_number_columns:
        new_value = st.text_input(label, key=f"edit_{column}").strip()
    elif is_number[column]:
        new_value = st.number_input(label, value=0.0, key="edit_number")
    else:
        new_value = st.text_input(label, key="edit_text")
    if st.button("Save change"):
        if column == "time" and not valid_earthquake_time(new_value):
            st.error("Enter the date and time as YYYY-MM-DD HH:MM:SS.")
        elif column == "tsunami" and new_value not in ["0", "1"]:
            st.error("Enter 0 for unflagged or 1 for flagged.") # i also added the security feature here.
        else:
            try:
                if column in whole_number_columns:
                    new_value = int(new_value)
                updated = update_record(conn, int(row_id), column, new_value)
            except ValueError:
                st.error("Enter a whole number.")
            except OverflowError:
                st.error("Enter a smaller whole number.")
            else:
                if updated:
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
