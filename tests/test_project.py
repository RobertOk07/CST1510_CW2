
import pandas as pd

from app_model.ai import ask_ai, build_data_summary
from app_model.db import connect_database
from app_model.records import add_record, count_records, delete_record, get_all_records, search_records, update_record
from app_model.schema import create_user_table
from app_model.users import get_user, login_user, register_user
from app_model.earthquake_summary import EarthquakeSummary # this test my earthquakes summery


def make_db(tmp_path):
    """A fresh, empty database in a temporary folder for each test."""
    conn = connect_database(tmp_path / "test.db")
    create_user_table(conn)
    return conn


def make_records(tmp_path):
    conn = make_db(tmp_path)
    pd.DataFrame({"name": ["a", "b"], "score": [1.0, 2.0]}).to_sql("records", conn, index=False)
    return conn


# ---- users ---------------------------------------------------------------------

def test_register_then_login(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "Longenough1!")[0] is True
    assert login_user(conn, "anna", "Longenough1!")[0] is True

def test_wrong_password_is_refused(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "Longenough1!")[0] is True #here it always checks  which asset exists first before giving the error,i added this function
    assert login_user(conn, "anna", "not-the-password")[0] is False


def test_duplicate_username_is_refused(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "Longenough1!")[0] is True #here it always checks which asset exists first before giving the error,i added this function
    assert register_user(conn, "ANNA", "Longenough1!")[0] is False


def test_password_is_not_stored_as_plain_text(tmp_path):
    conn = make_db(tmp_path)
    assert register_user(conn, "anna", "Longenough1!")[0] is True 
    assert "Longenough1!" not in get_user(conn, "anna")[2]


# ---- data ----------------------------------------------------------------------

def test_add_update_delete(tmp_path):
    conn = make_records(tmp_path)
    add_record(conn, {"name": "c", "score": 3.0})
    assert count_records(conn) == 3
    update_record(conn, 1, "score", 9.0)
    assert get_all_records(conn).iloc[0]["score"] == 9.0
    delete_record(conn, 1)
    assert count_records(conn) == 2


def test_search_finds_a_known_row(tmp_path):
    conn = make_records(tmp_path)
    assert len(search_records(conn, "name", "a")) == 1


def test_unknown_column_is_blocked(tmp_path):
    conn = make_records(tmp_path)
    try:
        search_records(conn, "score; DROP TABLE records", "x")
        assert False, "should have raised an error"
    except ValueError:
        pass
    
def test_password_without_uppercase_is_refused(tmp_path):
    conn = make_db(tmp_path)
    ok, message = register_user(conn, "anna", "longenough1!")
    assert ok is False
    assert "uppercase" in message
    
def test_password_without_special_character_is_refused(tmp_path):
    conn = make_db(tmp_path)
    ok, message = register_user(conn, "anna", "Longenough1")
    assert ok is False
    assert "special character" in message


def test_password_with_exactly_eight_characters_is_accepted(tmp_path):
    conn = make_db(tmp_path)
    ok, _ = register_user(conn, "anna", "Abcd1!xy")
    assert ok is True


def test_password_with_twenty_one_bytes_is_refused(tmp_path):
    conn = make_db(tmp_path)
    password = "Abcd1!" + "x" * 15
    ok, message = register_user(conn, "anna", password)
    assert ok is False
    assert "at most 20" in message


def test_earthquakes_atleast5():
    data = pd.DataFrame({
        "time": [
            "2026-12-16 10:00:00",
            "2026-12-16 11:00:00",
            "2026-12-16 12:00:00", # the time is spaced out by only 1h
            ],
        "mag": [4.9, 5.0, 5.1], # i chose 3 random magnitude 2 in my limit and 1 out.
    })
    summary = EarthquakeSummary(data) # i am creating a summary object and gave it 3 example earthquakes.
    counts = summary.count_earthquakes_by_day() # here i am asking that object to count earthquakes of magnitude 5.0 or higher for each day. It stores the result in counts.
    assert counts["2026-12-16"] == 2 # i am expecting 2 outputs because magnitude 5.0 and 5.1 both qualify. If the method returns 1, pytest marks the test as failed.


# ---- AI (no network: a fake client stands in) -----------------------------------

class FakeClient:
    """Pretends to be the AI client and remembers what it was sent."""

    def __init__(self):
        self.sent = None
        self.chat = self
        self.completions = self

    def create(self, **kwargs):
        self.sent = kwargs["messages"]
        message = type("Message", (), {"content": "fake answer"})()
        choice = type("Choice", (), {"message": message})()
        return type("Response", (), {"choices": [choice]})()


def test_summary_mentions_rows_and_columns():
    text = build_data_summary(pd.DataFrame({"x": [1, 2, 3]}))
    assert "3 rows" in text and "x" in text


def test_summary_counts_the_categories():
    text = build_data_summary(pd.DataFrame({"kind": ["cat", "cat", "dog"]}))
    assert "cat: 2" in text and "dog: 1" in text


def test_ask_ai_sends_the_question_and_returns_the_answer():
    client = FakeClient()
    answer = ask_ai("How many rows?", pd.DataFrame({"x": [1, 2]}), client=client)
    assert answer == "fake answer"
    assert client.sent[-1] == {"role": "user", "content": "How many rows?"}


def test_ask_ai_without_a_key_does_not_crash():
    assert "No API key" in ask_ai("hi", pd.DataFrame({"x": [1]}))