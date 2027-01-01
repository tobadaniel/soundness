"""quality scores, 0 to 100 per column and for the whole dataset.

a column starts at 100 and loses points for each problem found:
  missing values: up to 50 points, one point per 2 percent missing
  type problems: up to 50 points, one point per 2 percent of rows
  inconsistent categories: up to 20 points, one point per 5 percent of rows
  outliers: up to 10 points, one point per 10 percent of rows
a column with no usable values at all scores 0.
the dataset score is the mean of the column scores minus up to 10 points
for duplicate rows. scores never go below 0.
"""

from __future__ import annotations

from soundness.profile import ColumnProfile, DatasetProfile

MISSING_WEIGHT = 50.0
TYPE_WEIGHT = 50.0
CATEGORY_WEIGHT = 20.0
OUTLIER_WEIGHT = 10.0
DUPLICATE_WEIGHT = 10.0


def column_score(col: ColumnProfile) -> float:
    if col.missing_pct + col.type_problem_pct >= 100:
        return 0.0
    score = 100.0
    score -= col.missing_pct / 100 * MISSING_WEIGHT
    score -= col.type_problem_pct / 100 * TYPE_WEIGHT
    score -= col.inconsistent_pct / 100 * CATEGORY_WEIGHT
    score -= col.outlier_pct / 100 * OUTLIER_WEIGHT
    return round(max(0.0, score), 1)


def overall_score(profile: DatasetProfile) -> float:
    if not profile.columns_profile:
        return 0.0
    mean = sum(column_score(c) for c in profile.columns_profile) / len(
        profile.columns_profile
    )
    score = mean - profile.duplicate_pct / 100 * DUPLICATE_WEIGHT
    return round(max(0.0, score), 1)


def grade(score: float) -> str:
    if score >= 90:
        return "a"
    if score >= 75:
        return "b"
    if score >= 60:
        return "c"
    if score >= 40:
        return "d"
    return "f"
