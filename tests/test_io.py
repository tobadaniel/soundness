import pandas as pd
import pytest

from soundness.io import load


def test_load_csv(tmp_path):
    path = tmp_path / "a.csv"
    path.write_text("x,y\n1,2\n3,4\n")
    df = load(path)
    assert list(df.columns) == ["x", "y"]
    assert len(df) == 2


def test_load_excel(tmp_path):
    path = tmp_path / "a.xlsx"
    pd.DataFrame({"x": [1, 2], "y": [3, 4]}).to_excel(path, index=False)
    df = load(path)
    assert list(df.columns) == ["x", "y"]
    assert len(df) == 2


def test_load_missing_file_raises():
    with pytest.raises(FileNotFoundError):
        load("no-such-file.csv")


def test_load_unsupported_type_raises(tmp_path):
    path = tmp_path / "a.json"
    path.write_text("{}")
    with pytest.raises(ValueError, match="unsupported"):
        load(path)


def test_load_bundled_samples():
    clean = load("data/clean.csv")
    messy = load("data/messy.csv")
    assert len(clean) == 40
    assert len(messy) == 40
    assert list(clean.columns) == list(messy.columns)
