# Credit Funnel Leakage Analysis

*[Русская версия](README.md)*

An end-to-end analytics project: synthetic loan-application data, SQL marts in DuckDB and a Power BI dashboard that finds where a bank's credit funnel loses applications and answers one question: **what should we fix first?**

**Audience:** Head of Credit Risk / Product Owner of the lending pipeline.

![Dashboard](dashboard/screenshots/dashboard.png)

## Key findings

- **The biggest drop-off is at scoring:** 21.06% of all applications end in an automatic rejection (`scored / auto_reject`).
- **One channel is broken:** from 15 October 2023 the auto-reject rate in `partner_api_X` jumped from ~16% to ~86% (717 of 835 applications). All other channels stay at ~15%.
- **Estimated loss:** above the normal rejection level, the channel lost ~590 applications worth ~160 million in requested loans (the data has no currency).
- **Recommendation:** pause intake from `partner_api_X` and audit the API integration and the quality of the partner's traffic.

## Business questions

1. At which funnel step do we lose the most applications?
2. Which acquisition channel has an abnormal share of automatic rejections, and since when?
3. How much requested loan volume is lost because of that anomaly?

## Tech stack

| Layer | Tools |
|---|---|
| Data generation & quality checks | Python (pandas, numpy) |
| Data marts | SQL on DuckDB |
| Dashboard | Power BI Desktop |

## How it works

```
01_generate_data.py  ->  data/raw/credit_funnel_raw.csv  (10,000 applications, anomaly injected)
02_data_quality_check.py  ->  data types, nulls, duplicate IDs, value distributions
03_build_marts.py  ->  3 SQL marts  ->  data/marts/*.csv  ->  Power BI
```

### Data

One row per application, recorded at the **last funnel step it reached**.

| Column | Description |
|---|---|
| `application_id` | application ID |
| `event_date` | event date (1–30 October 2023) |
| `channel` | `mobile_app`, `branch`, `partner_api_X`, `website` |
| `region` | region |
| `funnel_step` | `applied`, `scored`, `manual_review`, `approved`, `disbursed` |
| `status` | `success`, `drop_off`, `auto_reject`, `manual_reject` |
| `requested_amount` | requested loan amount |

Because each application appears only at its last step, the auto-reject rate is calculated over **all applications of a channel per day**, not only over rows with `funnel_step = 'scored'` (that filter would give 100% for every channel).

### SQL marts

| Mart | Question it answers | SQL techniques |
|---|---|---|
| `mart_funnel_summary` | Where is the biggest drop-off? | `GROUP BY`, share of total with `SUM(COUNT(*)) OVER ()` |
| `mart_channel_performance` | Which channel rejects the most? | conditional aggregation (`SUM(CASE WHEN ...)`) |
| `mart_daily_rejections` | When and where did the anomaly start? | daily rates per channel, date casting |

## Repository structure

```
notebooks/
  00_project_context.md      business context, questions, data description
  01_generate_data.py        synthetic data generation (10,000 applications)
  02_data_quality_check.py   data quality checks
sql/
  03_build_marts.py          SQL marts in DuckDB -> data/marts/
data/
  raw/credit_funnel_raw.csv
  marts/                     mart_funnel_summary, mart_channel_performance, mart_daily_rejections
dashboard/
  credit_funnel_dashboard.pbix
  screenshots/dashboard.png
```

## How to run

```bash
pip install pandas numpy duckdb
cd notebooks
python 01_generate_data.py
python 02_data_quality_check.py
cd ../sql
python 03_build_marts.py
```

Then open `dashboard/credit_funnel_dashboard.pbix` in Power BI Desktop. The data sources are the CSV files in `data/marts/`. If the project folder is in a different place, update the path in Power Query (Transform data -> Source).

## What I would do next

- Move the SQL queries into separate `.sql` files and add tests for the marts.
- Add a pandas notebook with a deeper look at the funnel by region and loan amount.
- Replace synthetic data with a public lending dataset.

## Author

Fayzulla Saurov — QA engineer moving into data analytics. Banking background (TBC Bank, OTP Group).
GitHub: [luck9823](https://github.com/luck9823)

## dbt version (branch `dbt`)

The SQL marts are rebuilt as a dbt project on DuckDB in `credit_funnel/`:

- **Layers:** source `raw.credit_funnel_raw` (CSV) → `stg_applications` (types) → `int_applications_flagged` (success / reject flags) → 3 marts.
- **Tests:** 7 data tests on the marts (`unique`, `not_null`, `accepted_values`).
- **Docs:** model and column descriptions, lineage graph via `dbt docs`.
- **Power BI:** the macro `export_marts` writes the marts to `data/marts/*.csv`, the same files the dashboard reads.

Run it:

    cd credit_funnel
    pip install dbt-core dbt-duckdb
    dbt build --profiles-dir .
    dbt run-operation export_marts --profiles-dir .
