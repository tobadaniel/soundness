import pandas as pd
import pytest

from soundness.profile import profile_dataframe


def test_missing_values_counted():
    df = pd.DataFrame({"a": [1, None, 3, None], "b": ["x", "y", "z", "w"]})
    profile = profile_dataframe(df, name="t")
    col = profile.column("a")
    assert col.missing == 2
    assert col.missing_pct == 50.0


def test_duplicate_rows_counted():
    df = pd.DataFrame({"a": [1, 1, 2], "b": ["x", "x", "y"]})
    profile = profile_dataframe(df, name="t")
    assert profile.duplicate_rows == 1
    assert profile.duplicate_pct == pytest.approx(33.3, abs=0.1)


def test_type_problems_in_numeric_column():
    df = pd.DataFrame({"qty": [1, 2, 3, 4, 5, 6, 7, 8, 9, "five"]})
    profile = profile_dataframe(df, name="t")
    col = profile.column("qty")
    assert col.kind == "numeric"
    assert col.type_problems == ["five"]
    assert col.type_problem_pct == 10.0


def test_outliers_found_with_iqr():
    df = pd.DataFrame({"n": [10, 11, 12, 13, 14, 15, 16, 17, 18, 500]})
    profile = profile_dataframe(df, name="t")
    col = profile.column("n")
    assert 500.0 in col.outliers
    assert col.outlier_pct == 10.0


def test_inconsistent_categories_found():
    df = pd.DataFrame(
        {"city": ["lagos", "Lagos", "lagos ", "ibadan", "ibadan", "abuja"]}
    )
    profile = profile_dataframe(df, name="t")
    col = profile.column("city")
    assert "lagos" in col.inconsistent_categories
    assert sorted(col.inconsistent_categories["lagos"]) == [
        "Lagos",
        "lagos",
        "lagos ",
    ]
    assert col.inconsistent_pct == 50.0


def test_clean_column_has_no_issues():
    df = pd.DataFrame({"n": [1, 2, 3, 4, 5], "s": ["a", "b", "c", "d", "e"]})
    profile = profile_dataframe(df, name="t")
    for col in profile.columns_profile:
        assert col.missing == 0
        assert not col.type_problems
        assert not col.outliers
        assert not col.inconsistent_categories


def test_empty_dataframe_raises():
    with pytest.raises(ValueError, match="empty"):
        profile_dataframe(pd.DataFrame(), name="t")


def test_messy_sample_finds_every_problem():
    df = pd.read_csv("data/messy.csv")
    profile = profile_dataframe(df, name="messy")
    assert profile.rows == 40
    assert profile.duplicate_rows == 5
    qty = profile.column("quantity")
    assert qty.kind == "numeric"
    assert "five" in qty.type_problems
    assert "12a" in qty.type_problems
    assert "twelve" in qty.type_problems
    assert 400.0 in qty.outliers
    assert qty.missing == 3
    price = profile.column("unit_price")
    assert "1,200" in price.type_problems
    assert "₦850" in price.type_problems
    assert "free" in price.type_problems
    assert 25000.0 in price.outliers
    cat = profile.column("category")
    assert "drinks" in cat.inconsistent_categories
    assert "food" in cat.inconsistent_categories
    assert "household" in cat.inconsistent_categories
    date = profile.column("date")
    assert date.kind == "datetime"
    assert "not a date" in date.type_problems
