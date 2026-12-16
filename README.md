<Earthquake Tracking system>

M01094555-Robert Okonski-Degree: BSc Computer Science (Systems Engineering)

<Project Overview: I build a secure>

**Data:** <where it comes from, with the link>

## Run it

```
python -m pip install -r requirements.txt
python fetch_data.py        # get the data from the API
python load_data.py         # put it in the database
python -m streamlit run Home.py  # start the app
```

To use the Ask AI page, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and put your key in it (never upload that file).

## What is in it

| File | Job |
|---|---|
| `fetch_data.py` | gets the data from the API |
| `load_data.py` | copies it into the database |
| `Home.py`, `pages/` | the Streamlit app |
| `app_model/` | the code: database, users, data, login state, AI |
