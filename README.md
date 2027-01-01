![soundness report on the messy sample](screenshots/report.png)

# soundness

a data quality profiling toolkit. point it at a csv or excel file and it tells you what is wrong with the data: missing values, duplicate rows, values that do not match the column type, outliers, and categories spelled three different ways. every column gets a score from 0 to 100, and the whole file gets one too. the output is a single html file you can share as is.

## quickstart

```bash
pip install -r requirements.txt
soundness data/messy.csv -o report.html
```

or without installing:

```bash
python -m soundness data/messy.csv -o report.html
```

then open `report.html` in a browser. use it from python too:

```python
from soundness import load, profile_dataframe, build_report, overall_score

df = load("data/messy.csv")
profile = profile_dataframe(df, name="messy sample")
print(overall_score(profile))
open("report.html", "w").write(build_report(profile))
```

## what it checks

* missing values, per column and for the file
* duplicate rows, counted across the whole row
* type problems: values that do not fit the column, like `five` in a quantity column or `1,200` in a price column
* outliers: values outside the 1.5 iqr fences on numeric columns
* inconsistent categories: the same value spelled different ways, like `drinks`, `Drinks` and `drinks ` in one column
* dates it cannot parse, counted as type problems

a column counts as numeric when at least 80 percent of its values parse as numbers, and as a date column when at least 80 percent parse as dates. anything else is treated as text.

## how scoring works

every column starts at 100 and loses points for what is found:

* missing values: up to 50 points
* type problems: up to 50 points
* inconsistent categories: up to 20 points
* outliers: up to 10 points

a column with no usable values at all scores 0. the file score is the mean of the column scores minus up to 10 points for duplicate rows. grades run a at 90 and above, b at 75, c at 60, d at 40, and f below that.

## sample data

* `data/clean.csv`: 40 rows of market sales, no problems, scores 100
* `data/messy.csv`: the same shape with problems planted on purpose, 5 duplicate rows, missing values, type problems, outliers, and inconsistent categories
* `data/messy.xlsx`: the messy sample as an excel file
* `examples/clean-report.html` and `examples/messy-report.html`: the reports those files produce

## develop and test

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/python -m pytest
```

## license

mit. see `LICENSE`.
