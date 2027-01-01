"""load a csv or excel file into a pandas dataframe."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

SUPPORTED = {".csv", ".xlsx", ".xls"}


def load(path: str | Path) -> pd.DataFrame:
    """read path into a dataframe. raises valueerror for unsupported files."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"no such file: {path}")
    suffix = path.suffix.lower()
    if suffix not in SUPPORTED:
        raise ValueError(
            f"unsupported file type: {suffix}. soundness reads csv and excel files."
        )
    if suffix == ".csv":
        return pd.read_csv(path)
    return pd.read_excel(path)
