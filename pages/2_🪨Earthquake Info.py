# How many 5.0 or higher magnitude earthquake happened?
# How many earthqueakes were art least 50 km deep?
# Which magnitued type had a depth above 100m?
# For each earthquake how many tsunami occured?


import streamlit as st
import pandas as pd # i added pandas as new libary
from app_model.earthquake_summary import EarthquakeSummary # added my summery

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("🪨Earthquake Info")
conn = connect_database()
df = get_all_records(conn)
conn.close()

if df.empty:
    st.info("The database is empty. Run `python load_data.py` in the terminal first.")
    st.stop()

# choose what to look at
text_columns = list(df.select_dtypes(exclude="number").columns)
number_columns = [c for c in df.select_dtypes("number").columns if c != "row_id"]

category = st.sidebar.selectbox("Group by (text column)", text_columns)
value = st.sidebar.selectbox("Measure (number column)", number_columns)

# filter
total_rows = len(df)
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# headline numbers
c1, c2, c3 = st.columns(3)
shown_rows = len(df)
shown_percentage = round(shown_rows / total_rows * 100, 1)
c1.metric("Rows", f"{shown_rows} of {total_rows}")
c1.write(f"{shown_percentage}% of the dataset shown")
c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", df[value].max())

#charts
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())
right.subheader(f"Average {value} per {category}")
right.bar_chart(df.groupby(category)[value].mean())


#My first question
dates = pd.to_datetime(df["time"]).dt.strftime("%Y-%m-%d")
summary = EarthquakeSummary(df)
magnitude_earthquake1 = summary.count_earthquakes_by_day()

st.subheader("How many 5.0 or higher magnitude earthquake happened?")
st.line_chart(magnitude_earthquake1)
st.metric("Total earthquakes with magnitude 5.0 or higher", magnitude_earthquake1.sum())

#My second question
earthquakes_50= df["depth_km"] >= 50
earthquakes_5 = (earthquakes_50.groupby(dates).sum())
st.subheader("Earthquakes at least 50 km deep by date")
st.area_chart(earthquakes_5)

deep_earthquakes =df[df["depth_km"] >= 50]
st.metric(" How many earthquakes are at least 50 km deep?", len(deep_earthquakes))

#My 3rd question
below_100_metres =df[df["depth_km"] > 0.1]
st.subheader("Which magnitude types had earthquakes deeper than 100 metres?")
st.bar_chart(below_100_metres["mag_type"].value_counts(), horizontal=True)

#My 4th question
tsunami_earthquakes = df[df["tsunami"] == 1]
st.metric("How many tsunami happened in total?", len(tsunami_earthquakes))

daily_counts = summary.count_by_day()
st.subheader("Earthquakes recorded per day")
st.bar_chart(daily_counts)
