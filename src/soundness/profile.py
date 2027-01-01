"""profile a dataframe for data quality problems.

checks per column: missing values, type problems, outliers, inconsistent
categories. checks per dataset: duplicate rows.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

import pandas as pd

OUTLIER_FENCE = 1.5
TYPE_MATCH_FRACTION = 0.8
CATEGORY_MAX_UNIQUE = 50


@dataclass
class ColumnProfile:
    name: str
    kind: str  # numeric, text, datetime, boolean
    total: int
    missing: int
    missing_pct: float
    unique: int
    type_problems: list = field(default_factory=list)
    type_problem_pct: float = 0.0
    outliers: list = field(default_factory=list)
    outlier_pct: float = 0.0
    inconsistent_categories: dict = field(default_factory=dict)
    inconsistent_pct: float = 0.0
    top_values: list = field(default_factory=list)
    numeric_values: object = None  # series of numbers used for outliers


@dataclass
class DatasetProfile:
    name: str
    rows: int
    columns: int
    duplicate_rows: int
    duplicate_pct: float
    columns_profile: list = field(default_factory=list)

    def column(self, name: str) -> ColumnProfile:
        for col in self.columns_profile:
            if col.name == name:
                return col
        raise KeyError(name)


def _is_text_like(series: pd.Series) -> bool:
    return series.dtype == object or str(series.dtype).startswith("str")


def _numeric_conversion(series: pd.Series) -> pd.Series:
    """values converted to numbers, non numeric values become nan."""
    return pd.to_numeric(series, errors="coerce")


def _datetime_conversion(series: pd.Series) -> pd.Series:
    return pd.to_datetime(series, errors="coerce", format="mixed")


def _find_type_problems(series: pd.Series, converted: pd.Series) -> tuple:
    """non empty values that failed conversion while most values converted.

    returns the distinct bad values and how many rows hold them.
    """
    present = series[series.notna()]
    bad = present[converted.loc[present.index].isna()]
    return [str(v) for v in bad.unique()], len(bad)


def _find_outliers(numeric: pd.Series) -> tuple:
    """values outside the 1.5 iqr fences.

    returns the distinct outlier values and how many rows hold them.
    """
    clean = numeric.dropna()
    if len(clean) < 4:
        return [], 0
    q1 = clean.quantile(0.25)
    q3 = clean.quantile(0.75)
    iqr = q3 - q1
    if iqr == 0:
        return [], 0
    low = q1 - OUTLIER_FENCE * iqr
    high = q3 + OUTLIER_FENCE * iqr
    outside = clean[(clean < low) | (clean > high)]
    return [float(v) for v in outside.unique()], len(outside)


def _norm_category(value: object) -> str:
    text = str(value).strip().lower()
    return re.sub(r"\s+", " ", text)


def _find_inconsistent_categories(series: pd.Series) -> dict:
    """raw spellings that collapse to one value once case and space are ignored."""
    present = series[series.notna()].astype(str)
    if present.nunique() > CATEGORY_MAX_UNIQUE:
        return {}
    groups: dict[str, list] = {}
    for raw in present.unique():
        groups.setdefault(_norm_category(raw), []).append(raw)
    inconsistent = {k: sorted(v) for k, v in groups.items() if len(v) > 1}
    return inconsistent


def _profile_column(name: str, series: pd.Series) -> ColumnProfile:
    total = len(series)
    missing = int(series.isna().sum())
    missing_pct = round(100 * missing / total, 1) if total else 0.0
    unique = int(series.nunique(dropna=True))
    present = series[series.notna()]
    top = [
        (str(value), int(count))
        for value, count in present.value_counts().head(5).items()
    ]

    col = ColumnProfile(
        name=name,
        kind="text",
        total=total,
        missing=missing,
        missing_pct=missing_pct,
        unique=unique,
        top_values=top,
    )

    if pd.api.types.is_bool_dtype(series.dtype):
        col.kind = "boolean"
        return col
    if pd.api.types.is_numeric_dtype(series.dtype):
        col.kind = "numeric"
        col.numeric_values = series
        col.outliers, outlier_rows = _find_outliers(series)
        col.outlier_pct = round(100 * outlier_rows / total, 1) if total else 0.0
        return col
    if pd.api.types.is_datetime64_any_dtype(series.dtype):
        col.kind = "datetime"
        return col

    # text like column: try to read it as numbers, then as dates.
    numeric = _numeric_conversion(series)
    numeric_ok = int(numeric.notna().sum())
    if len(present) and numeric_ok / len(present) >= TYPE_MATCH_FRACTION:
        col.kind = "numeric"
        col.type_problems, bad_rows = _find_type_problems(series, numeric)
        col.type_problem_pct = round(100 * bad_rows / total, 1) if total else 0.0
        col.numeric_values = numeric
        col.outliers, outlier_rows = _find_outliers(numeric)
        col.outlier_pct = round(100 * outlier_rows / total, 1) if total else 0.0
        return col

    dates = _datetime_conversion(series)
    dates_ok = int(dates.notna().sum())
    if len(present) and dates_ok / len(present) >= TYPE_MATCH_FRACTION:
        col.kind = "datetime"
        col.type_problems, bad_rows = _find_type_problems(series, dates)
        col.type_problem_pct = round(100 * bad_rows / total, 1) if total else 0.0
        return col

    col.kind = "text"
    col.inconsistent_categories = _find_inconsistent_categories(series)
    if col.inconsistent_categories:
        messy = {
            raw
            for variants in col.inconsistent_categories.values()
            for raw in variants
        }
        affected = int(present.astype(str).isin(messy).sum())
        col.inconsistent_pct = round(100 * affected / total, 1) if total else 0.0
    return col


def profile_dataframe(df: pd.DataFrame, name: str = "dataset") -> DatasetProfile:
    """profile every column of df and count duplicate rows."""
    if df.empty:
        raise ValueError("cannot profile an empty dataset")
    duplicate_rows = int(df.duplicated().sum())
    rows = len(df)
    profile = DatasetProfile(
        name=name,
        rows=rows,
        columns=len(df.columns),
        duplicate_rows=duplicate_rows,
        duplicate_pct=round(100 * duplicate_rows / rows, 1) if rows else 0.0,
        columns_profile=[
            _profile_column(str(name), df[name]) for name in df.columns
        ],
    )
    return profile
