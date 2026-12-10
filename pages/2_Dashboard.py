# How many 5.0 or higher magnitude earthquake happened?
# How many earthqueakes were art least 50 km deep?
# Which magnitued type had a depth above 100m?
# For each earthquake how many tsunami occured?


import streamlit as st

from app_model.db import connect_database
from app_model.records import get_all_records
from app_model.session import require_login

st.set_page_config(page_title="Dashboard", layout="wide")
require_login()

st.title("Dashboard")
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
choices = sorted(df[category].dropna().unique())
chosen = st.sidebar.multiselect(f"Show these {category} values", choices, default=choices)
df = df[df[category].isin(chosen)].dropna(subset=[value])

if df.empty:
    st.warning("No rows match these filters.")
    st.stop()

# headline numbers
c1, c2, c3 = st.columns(3)
c1.metric("Rows", len(df))
c2.metric(f"Average {value}", round(df[value].mean(), 2))
c3.metric(f"Highest {value}", df[value].max())

# charts
left, right = st.columns(2)
left.subheader(f"Rows per {category}")
left.bar_chart(df[category].value_counts())
right.subheader(f"Average {value} per {category}")
right.bar_chart(df.groupby(category)[value].mean())


#My first question
strong_earthquakes= df[df["mag"] >= 5.0]
st.metric("How many 5.0 or higher magnitude earthquake happened?",len(strong_earthquakes))

#My second question
deep_earthquakes =df[df["depth_km"] >= 50]
st.metric(" How many earthquakes are at least 50 km deep?", len(deep_earthquakes))

#My 3rd question
below_100_metres =df[df["depth_km"] > 0.1]
st.subheader("Which magnitude types had earthquakes deeper than 100 metres?")
st.bar_chart(below_100_metres["mag_type"].value_counts())

#My 4th question
tsunami_earthquakes = df[df["tsunami"] == 1]
st.metric("How many tsunami happened in total?", len(tsunami_earthquakes))


st.subheader(f"Every row: {value}")
st.line_chart(df[value].reset_index(drop=True))