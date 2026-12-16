# Earthquake Monitoring System

I build a Streamlit app for exploring and managing USGS earthquake records.

[Live app](https://cst1510cw2-kf2jhfswqdtbh7q7dczha6.streamlit.app) · [GitHub repository](https://github.com/RobertOk07/CST1510_CW2) · [Report a bug](https://github.com/RobertOk07/CST1510_CW2/issues)

## About

This app brings earthquake records into one place so any user can search the data and see patterns in magnitude, depth, and time for earthquakes. The records come from the [USGS Earthquake Catalog API](https://earthquake.usgs.gov/fdsnws/event/1/)-this way provided by our course teacher, it's not my own source.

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

When you first open the files, run `Home.py` sets up the users table and loads `DATA/raw.csv` into SQLite if the records table is missing.

### Configuration

The chatbot is optional. To enable it locally, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml` and set the following value.

```toml
AI_API_KEY = "your-groq-key"- use your own API not my own, thanks.
```

Keep the real key in the ignored secrets file( the gitignore). For the hosted app, set `AI_API_KEY` in Streamlit Community Cloud’s Secrets settings.

## How to use

1. Open **Home**, register, and log in.
2. Open **Data Set** to find records.
3. Open **Earthquake Info** to explore the charts and totals.
4. Open **Manage Earthquake Records** to add a row or edit or delete an existing row by its `row_id`. Enter timestamps in `YYYY-MM-DD HH:MM:SS` format. All formates are explaind.
5. Open **AI Chatbot** to ask a question about the dataset if the API.

## Project Structure

| File or folder | What it does |
|---|---|
| `Home.py` | Starts the app, sets up SQLite on first launch, and displays the account forms. |
| `pages/` | Contains Data Set, Earthquake Info, Manage Earthquake Records, and AI Chatbot. |
| `app_model/db.py` and `app_model/schema.py` | Connect to SQLite and create the users table. |
| `app_model/users.py` and `app_model/session.py` | Handle registration, sign-in, and login state. |
| `app_model/records.py` | Loads, searches, and updates earthquake records. |
| `app_model/earthquake_summary.py` | Counts earthquakes by day, including events of magnitude 5.0 or higher. |
| `app_model/ai.py` | Builds the dataset summary and sends the chat request. |
| `DATA/raw.csv` | The saved dataset used on first launch. |
| `fetch_data.py` and `load_data.py` | Fetch and clean fresh data, then load the CSV into SQLite. |
| `.streamlit/secrets.toml.example` | Shows how to configure the optional AI key. |
| `requirements.txt` | Lists the libraries used by the app and tests. |
| `tests/test_project.py` | Tests authentication, database operations, AI behaviour, and earthquake counts. |

## Security features

- The password needs at least 8 characters and one capital letter. The user also has to type it twice, and the form rejects it if the two entries are diffrent. Streamlit hides the password fields while the user types
-Pages are locked until the user has loged in
- `.gitignore` excludes the local SQLite database and the file containing the real AI key.

## Run the Tests

From the project folder run in the terminal:

```bash
python -m pytest -q tests
```
The suite has 13 tests. The magnitude test uses three events on one day and expects a count of two, including the event at exactly 5.0.

## Deployment

The [hosted app](https://cst1510cw2-kf2jhfswqdtbh7q7dczha6.streamlit.app) runs on Streamlit Community Cloud. It uses the `main` branch of `RobertOk07/CST1510_CW2` and starts from `Home.py`.

| Submission link | URL |
|---|---|
| Demo video | |

## Author

**Robert Okonski** · M01094555 · [GitHub](https://github.com/RobertOk07)

BSc Computer Science (Systems Engineering). Built for **CST1510 Coursework 2**.

## Acknowledgements

- Earthquake records from the [USGS Earthquake Catalog](https://earthquake.usgs.gov/fdsnws/event/1/).
- Project follows the structure and deployment guidance from the CST1510 weekly labs and examples.
- Codex helped with debugging, explaining code, planning tests, and organising this README. I made use of the README template send by Aisha.
