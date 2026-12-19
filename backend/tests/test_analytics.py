import pandas as pd
from app.analytics import profile, dashboard, answer_question

def test_profile_and_dashboard():
    df = pd.DataFrame({"Revenue": [10, 20], "Profit": [2, 5], "Product": ["A", "B"]})
    assert profile(df)["rows"] == 2
    assert dashboard(df)["revenue"] == 30.0
    assert dashboard(df)["profit"] == 7.0

def test_question_uses_actual_values():
    df = pd.DataFrame({"Sales": [100, 200]})
    answer, evidence = answer_question(df, "What is my total revenue?")
    assert evidence["total"] == 300.0
