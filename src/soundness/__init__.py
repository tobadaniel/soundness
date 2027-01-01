"""soundness: profile csv and excel files, score every column, share a report."""

from soundness.io import load
from soundness.profile import profile_dataframe
from soundness.report import build_report
from soundness.scores import grade, overall_score

__all__ = ["load", "profile_dataframe", "build_report", "overall_score", "grade"]
__version__ = "0.1.0"
