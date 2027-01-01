import pandas as pd
import pytest

from soundness.profile import profile_dataframe
from soundness.scores import column_score, grade, overall_score


def test_clean_data_scores_100():
    df = pd.DataFrame({"n": [1, 2, 3, 4, 5], "s": ["a", "b", "c", "d", "e"]})
    profile = profile_dataframe(df, name="t")
    assert overall_score(profile) == 100.0
    assert grade(100.0) == "a"


def test_missing_values_lower_the_score():
    df = pd.DataFrame({"a": [1, None, 3, None], "b": [1, 2, 3, 4]})
    profile = profile_dataframe(df, name="t")
    col = profile.column("a")
    assert column_score(col) == 75.0  # 50 percent missing, 50 point weight
    assert overall_score(profile) == 87.5


def test_duplicates_lower_the_dataset_score():
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    profile = profile_dataframe(df, name="t")
    assert overall_score(profile) == pytest.approx(96.7, abs=0.1)


def test_grade_boundaries():
    assert grade(90) == "a"
    assert grade(89.9) == "b"
    assert grade(75) == "b"
    assert grade(74.9) == "c"
    assert grade(60) == "c"
    assert grade(59.9) == "d"
    assert grade(40) == "d"
    assert grade(39.9) == "f"


def test_score_never_below_zero():
    df = pd.DataFrame(
        {"a": [None] * 10, "b": [None] * 10, "c": [None] * 10}
    )
    profile = profile_dataframe(df, name="t")
    assert overall_score(profile) == 0.0
    assert grade(0.0) == "f"


def test_messy_sample_scores_below_clean():
    clean = profile_dataframe(pd.read_csv("data/clean.csv"), name="clean")
    messy = profile_dataframe(pd.read_csv("data/messy.csv"), name="messy")
    assert overall_score(clean) == 100.0
    assert overall_score(messy) < 100.0
    assert overall_score(messy) > 0.0
