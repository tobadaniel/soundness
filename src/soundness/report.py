"""build a single file html report from a dataset profile.

the report is self contained: inline css, no external assets, so the file
can be shared on its own. copy is lowercase, no dash punctuation.
"""

from __future__ import annotations

import html

from soundness.profile import DatasetProfile
from soundness.scores import column_score, grade, overall_score

CSS = """
body { font-family: system-ui, -apple-system, sans-serif; background: #faf7f2;
  color: #1a1a1a; margin: 0; padding: 32px 24px; line-height: 1.5; }
.wrap { max-width: 860px; margin: 0 auto; }
h1 { font-size: 28px; margin: 0 0 4px; letter-spacing: -0.02em; }
.sub { color: #555; margin: 0 0 24px; }
.score { display: flex; align-items: baseline; gap: 16px; margin: 0 0 24px;
  padding: 20px; background: #fff; border: 1px solid #e3ddd2; border-radius: 8px; }
.big { font-size: 56px; font-weight: 700; line-height: 1; }
.grade { font-size: 28px; font-weight: 700; color: #1a7f37; }
.grade.low { color: #b3261e; }
.meta { color: #555; }
.cards { display: grid; grid-template-columns: repeat(5, 1fr); gap: 12px; margin-bottom: 32px; }
.card { background: #fff; border: 1px solid #e3ddd2; border-radius: 8px; padding: 12px; }
.card .n { font-size: 24px; font-weight: 700; }
.card .l { font-size: 13px; color: #555; }
.card .n.bad { color: #b3261e; }
.card .n.good { color: #1a7f37; }
h2 { font-size: 20px; margin: 32px 0 12px; }
.col { background: #fff; border: 1px solid #e3ddd2; border-radius: 8px;
  padding: 16px; margin-bottom: 12px; }
.col h3 { margin: 0 0 8px; font-size: 17px; }
.bar { height: 8px; background: #eee7db; border-radius: 4px; overflow: hidden; margin: 8px 0; }
.bar i { display: block; height: 100%; background: #1a7f37; }
.bar i.mid { background: #b7791f; }
.bar i.low { background: #b3261e; }
table { border-collapse: collapse; width: 100%; font-size: 14px; }
td, th { text-align: left; padding: 4px 8px 4px 0; vertical-align: top; }
th { color: #555; font-weight: 600; }
.issues { margin: 8px 0 0; padding-left: 18px; }
.issues li { margin-bottom: 4px; }
.issues li::marker { color: #b3261e; }
.ok { color: #1a7f37; }
.foot { color: #888; font-size: 13px; margin-top: 32px; }
"""


def _esc(value: object) -> str:
    return html.escape(str(value))


def _bar_class(score: float) -> str:
    if score >= 75:
        return ""
    if score >= 60:
        return "mid"
    return "low"


def _column_section(col) -> str:
    score = column_score(col)
    issues: list[str] = []
    if col.missing:
        issues.append(f"{col.missing} missing values ({col.missing_pct}%)")
    if col.type_problems:
        shown = ", ".join(_esc(v) for v in col.type_problems[:5])
        issues.append(f"type problems: {shown}")
    if col.outliers:
        shown = ", ".join(_esc(v) for v in col.outliers[:5])
        issues.append(f"outliers: {shown}")
    if col.inconsistent_categories:
        for norm, variants in col.inconsistent_categories.items():
            shown = ", ".join(_esc(v) for v in variants)
            issues.append(f"inconsistent spelling of {norm}: {shown}")
    issues_html = (
        "<ul class='issues'>" + "".join(f"<li>{i}</li>" for i in issues) + "</ul>"
        if issues
        else "<p class='ok'>no issues found</p>"
    )
    top_rows = "".join(
        f"<tr><td>{_esc(value)}</td><td>{count}</td></tr>"
        for value, count in col.top_values
    )
    return f"""
<section class='col'>
<h3>{_esc(col.name)} <span class='meta'>({col.kind}, score {score})</span></h3>
<div class='bar'><i class='{_bar_class(score)}' style='width:{score}%'></i></div>
<table>
<tr><th>values</th><td>{col.total - col.missing} present, {col.unique} unique</td></tr>
<tr><th>most common</th><td><table>{top_rows}</table></td></tr>
</table>
{issues_html}
</section>
"""


def build_report(profile: DatasetProfile) -> str:
    """render the full html report for a profile."""
    score = overall_score(profile)
    letter = grade(score)
    grade_class = "" if score >= 60 else "low"
    total_missing = sum(c.missing for c in profile.columns_profile)
    total_type = sum(len(c.type_problems) for c in profile.columns_profile)
    total_outliers = sum(len(c.outliers) for c in profile.columns_profile)
    total_categories = sum(
        len(c.inconsistent_categories) for c in profile.columns_profile
    )
    cards = [
        (profile.rows, "rows"),
        (profile.columns, "columns"),
        (total_missing, "missing values"),
        (profile.duplicate_rows, "duplicate rows"),
        (total_type + total_outliers + total_categories, "other issues"),
    ]
    def _card(n: int, label: str) -> str:
        if label in ("rows", "columns"):
            cls = ""
        elif n > 0:
            cls = "bad"
        else:
            cls = "good"
        return f"<div class='card'><div class='n {cls}'>{n}</div><div class='l'>{label}</div></div>"

    cards_html = "".join(_card(n, label) for n, label in cards)
    columns_html = "".join(
        _column_section(c) for c in profile.columns_profile
    )
    return f"""<!DOCTYPE html>
<html lang='en'>
<head>
<meta charset='utf-8'>
<meta name='viewport' content='width=device-width, initial-scale=1'>
<title>soundness report: {_esc(profile.name)}</title>
<style>{CSS}</style>
</head>
<body>
<div class='wrap'>
<h1>soundness report</h1>
<p class='sub'>{_esc(profile.name)} &middot; {profile.rows} rows &middot; {profile.columns} columns</p>
<div class='score'>
<span class='big'>{score}</span>
<span class='grade {grade_class}'>grade {letter}</span>
<span class='meta'>overall quality score, 0 to 100</span>
</div>
<div class='cards'>{cards_html}</div>
<h2>columns</h2>
{columns_html}
<p class='foot'>generated by soundness, a data quality profiling toolkit</p>
</div>
</body>
</html>
"""
