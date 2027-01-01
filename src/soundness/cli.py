"""command line: profile a file and write an html report."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from soundness.io import load
from soundness.profile import profile_dataframe
from soundness.report import build_report
from soundness.scores import grade, overall_score


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="soundness",
        description="profile a csv or excel file and write an html quality report",
    )
    parser.add_argument("input", help="csv or excel file to profile")
    parser.add_argument(
        "-o",
        "--output",
        default="soundness-report.html",
        help="where to write the html report",
    )
    parser.add_argument(
        "--title",
        default=None,
        help="name shown in the report, defaults to the input file name",
    )
    args = parser.parse_args(argv)

    try:
        df = load(args.input)
    except (FileNotFoundError, ValueError) as exc:
        print(f"soundness: {exc}", file=sys.stderr)
        return 1
    name = args.title or Path(args.input).name
    try:
        profile = profile_dataframe(df, name=name)
    except ValueError as exc:
        print(f"soundness: {exc}", file=sys.stderr)
        return 1
    score = overall_score(profile)
    output = Path(args.output)
    output.write_text(build_report(profile), encoding="utf-8")
    print(
        f"{name}: {profile.rows} rows, {profile.columns} columns, "
        f"score {score} (grade {grade(score)}), "
        f"{profile.duplicate_rows} duplicate rows"
    )
    print(f"report written to {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
