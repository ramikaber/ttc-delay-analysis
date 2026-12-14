# TTC Subway Delay Analysis

**Skills shown:** SQL (SQLite and T-SQL on Azure SQL Database), data cleaning, a Power BI dashboard, and a small machine learning model in Python (scikit-learn), all on real public data.

**Data:** City of Toronto Open Data, TTC Subway Delay Data (file named 2025, but the records run from January 2025 to September 2026), 47,915 rows.

## Dashboard

![TTC Subway Delays 2025 dashboard](dashboard/dashboard.png)

Built in Power BI from the cleaned SQLite table. It has 3 KPI cards, a top-10 stations bar chart, a delays-by-month line chart, a day-by-hour heatmap, and a subway line filter. The file is `dashboard/ttc-delay-dashboard.pbix`.

## What I found (dashboard)

The dashboard keeps only delays of 1 minute or more on the subway lines YU, BD and SHP.

- **16,548 delays** cost riders **126,575 minutes** between January 2025 and September 2026, an average of 7.65 minutes each.
- **Rush hours are the worst.** Delays peak at 5 pm (1,085) and 8 am (1,074), with another high at 6 am (1,050). The quietest hours are 3 and 4 am.
- **Wednesday and Thursday tie for the worst day** (2,611 each). Sunday is the quietest (1,771).
- **Kipling Station had the most delays (631)**, followed by Kennedy BD (577) and Bloor (537).
- **Line 1 (YU) had 9,038 delays versus 6,854 for Line 2 (BD)**, about 32% more.
- **Monthly counts dipped in late 2025**: 1,361 in September, 704 in October, 842 in December, then 993 in January 2026. I have not checked why, so I can't say whether the dip is a real improvement or a gap in how the data was recorded.

## SQL results (all 47,915 records)

These come from `sql/02_analysis.sql` and count every record in the file, so the totals are larger than the dashboard's.

- Total records: 47,915
- Station with the most delays: Bloor Station, 1,967 delays
- Station losing the most minutes: Eglinton Station, 4,091 minutes
- Worst line by delay count: YU, averaging 7.5 minutes per delay
- Worst day of the week: Thursday

## How it works

1. Loaded the raw CSV into SQLite as `raw_delays`.
2. `sql/01_clean.sql` renames columns and converts minutes to numbers.
3. `sql/02_analysis.sql` answers five questions with GROUP BY queries.
4. Power BI reads the cleaned table. In Power Query I kept only delays of 1 minute or more, and only the YU, BD and SHP lines.

## Run it

1. Download the CSV from open.toronto.ca into `data/`.
2. In DB Browser for SQLite: File -> Import -> Table from CSV, and name it `raw_delays`.
3. Run `sql/01_clean.sql`, then `sql/02_analysis.sql`.

## Azure SQL Database

I moved the data from a local SQLite file into an **Azure SQL Database** (free serverless tier) and pointed a copy of the Power BI dashboard at it.

- Loaded all 47,915 records into Azure SQL with the SSMS Import Flat File wizard.
- Rewrote the 5 SQLite analysis queries in **T-SQL**: `TOP` instead of `LIMIT`, and `CAST` to `FLOAT` so averages keep their decimals.
- Checked the Azure results against the dashboard. Both give the same figures: **16,548 delays, 126,575 minutes lost, 7.65 minute average** (lines YU, BD and SHP, delays of 1+ minutes).
- Changed the Power BI source from the CSV to the Azure SQL table by editing the Power Query source step. All the later steps stayed the same.

| File | What it does |
|---|---|
| `sql/azure/01_clean_tsql.sql` | Builds the clean `dbo.delays` table from the raw import |
| `sql/azure/02_analysis_tsql.sql` | The 5 analysis queries plus the reconciliation check |

![Dashboard reading from Azure SQL](dashboard/dashboard-azure.png)

The server name and login are not in this repo.


## Machine learning: predicting long delays

**Question:** given when and where a delay is reported, can we predict whether it will be a long one (5+ minutes)?

- Data: the same 16,548 delays on lines 1, 2 and 4 (1+ minute) used in the dashboard
- Features: hour, month, day of week, line, direction, station (top 40, rest grouped as OTHER). The delay code is left out on purpose because it is the cause, only known after the event
- Split by time, not at random: trained on the first 80% of the incidents, tested on the most recent 20% (3,310 delays)
- Models: logistic regression and a random forest, compared with a baseline that always guesses the majority class

| Model | Accuracy | ROC AUC |
|---|---|---|
| Baseline (majority class) | 0.439 | 0.500 |
| Logistic regression | 0.585 | 0.634 |
| Random forest | 0.579 | 0.641 |

**Result:** both models beat the baseline, but only modestly (ROC AUC about 0.64). When and where a delay happens tells you a little about how long it will last, not a lot. The cause (the delay code) probably matters more.

![ROC curve](ml/roc_curve.png)

**Run it:**
```
pip install -r requirements.txt
python ml/train_model.py
```
**What I'd do next:** add the delay code as a feature to see how much it helps, and try predicting minutes lost instead of long vs short.

## Excel summary workbook

To show the same results in a format business teams use, I rebuilt them in Excel: `excel/ttc-delays-excel.xlsx`.

- **Data sheet:** the same 16,548 delays (lines YU, BD and SHP, 1+ minutes) used in the dashboard, plus three formula columns: month, line name (**VLOOKUP** into a small Lines table) and a flag for delays of 5+ minutes (**IF**).
- **3 PivotTables:** delays by station, by hour of day (with a PivotChart), and by line and delay length.
- **Findings:** Kipling Station had the most delays (631). Delays peak at 5 pm (1,085) and 8 am (1,074). Line 1 had 9,038 delays, Line 2 had 6,854 and Line 4 had 656. 8,496 of the 16,548 delays (51%) lasted 5 minutes or more.
- The totals match the SQL and Power BI results.
