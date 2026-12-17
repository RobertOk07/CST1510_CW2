# Earthquake Monitoring System

I build a Streamlit app for exploring and managing  earthquake records.

[Live app](https://cst1510cw2-kf2jhfswqdtbh7q7dczha6.streamlit.app) · [GitHub repository](https://github.com/RobertOk07/CST1510_CW2)

## About

This app takes earthquake records so any user can search the data and see the magnitude, depth, and time for earthquakes. The records come from the [USGS Earthquake Catalog API](https://earthquake.usgs.gov/fdsnws/event/1/)-this was provided by our course teacher, it's not my own source.

## Features

- **Register and log in.** Passwords are hashed with bcrypt before they are stored.
- **Data Set.** Search, sort, and filter the earthquake records.
- **Earthquake Info.** View daily counts, charts for magnitude and depth, and the number of earthquake records flagged for tsunami.
- **Manage Earthquake Records.** Add, edit, or delete records in SQLite. The app checks timestamps before saving them.
- **AI Chatbot.** Ask questions about a summary of the dataset through Groq when an API key is configured.

## Tech Stack

| Area | Tools |
|---|---|
| Language | Python, tested locally with 3.14.6(this is the version i use, any older version should work when using locally) |
| Web app | Streamlit and Streamlit Community Cloud(for deployment, fully deployed online, link is provided) |
| Database | SQLite |
| Authentication | bcrypt and Streamlit secrets |
| Data | pandas and requests |
| AI | Groq API |
| Testing | pytest |

## Getting Started(Mac version, i am not sure if this will work fully on windows because i have a mac.)

You need Python and Git. Run these commands in a terminal.

```bash
git clone https://github.com/RobertOk07/CST1510_CW2.git
cd CST1510_CW2
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt #this downloads the data
python -m streamlit run Home.py #this runs my app 
```

When you first open the files, run `Home.py`.

### Configuration

The chatbot does not work locally. To make it work locally, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and set the following value.

```toml
AI_API_KEY = "your API key comes here" - use your own API key not my own, thanks.
```

Keep the real key in the ignored secrets file( the gitignore). For the hosted app, set `AI_API_KEY` in Streamlit Community Cloud’s Secrets settings.

## How to use the app

1. Open **Home**, register or log in if you have a account.
2. Open **Data Set** to find all the records.
3. Open **Earthquake Info** to explore all the charts and posters.
4. Open **Manage Earthquake Records** here you can add, edit or remove rows from the records
5. Open **AI Chatbot**  here you can ask any question about the dataset.

## Security features

- The password needs at least 8 characters and one capital letter. The user also has to type it twice, and the form rejects it if the two entries are different from each other. Streamlit hides the password areas while the user types, this is to prevent password stealing.
-Pages are locked until the user has logged in

## Run the Tests

From the project folder run in the terminal:

```bash
python -m pytest -q tests
```
The code has 13 tests. The magnitude test uses three events on one day and expects a count of two, including the event at exactly 5.0.

## Deployment

The [hosted app](https://cst1510cw2-kf2jhfswqdtbh7q7dczha6.streamlit.app) runs on Streamlit Community Cloud. It uses the `main` branch of `RobertOk07/CST1510_CW2` and starts from `Home.py`.

## Creator

Robert Okonski-M01094555 

BSc Computer Science (Systems Engineering). Built for CST1510 Coursework 2.

- Earthquake records are from the USGS Earthquake Catalog.
- Project follows the structure and deployment guidance from the CST1510 weekly labs and examples.
- I made use of the README template send by Aisha.
