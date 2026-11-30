# Kerja Mismatch

**Malaysia's skills mismatch, in data.** An open-data project on
skills-related underemployment: tertiary-educated Malaysians working in jobs
that do not use their qualifications — and the wages that follow.

![Overview](docs/screenshots/overview.png)

| Personal check | |
|---|---|
| ![Check my salary](docs/screenshots/personal.png) | |

## The problem

Malaysia does not only have unemployment. It has **underemployment**:

- **35.0%** of employed tertiary-educated workers are in semi-skilled or low-skilled jobs
- **1.96 million** people are affected
- **64.1%** of workers aged 15–24 are underemployed
- Youth unemployment (15–24) is **10.2%**
- Median monthly wage is **RM 2,940** (2025); elementary occupations pay about **RM 1,758**

## What it shows

| Page | Content |
|---|---|
| **Overview** | Key indicators, underemployment trend, who is affected |
| **Underemployment** | Rates and persons by age and sex, plus youth unemployment |
| **Qualifications & pay** | Median wage by education and certificate, wage premium, trends |
| **Occupations** | Median wage by occupation, recipients, selected-occupation trend |
| **States** | Nominal and real median wages by state, unemployment by state |
| **Check my salary** | Salary percentile, comparison with state and occupation medians, mismatch risk |
| **About** | Definitions, data sources, method, caveats |

English and Bahasa Melayu, with a sidebar toggle.

## Data

| Source | Dataset |
|---|---|
| OpenDOSM | `lfs_qtr_sru_age`, `lfs_qtr_sru_sex`, `lfs_month_youth`, `lfs_month`, `lfs_qtr_state` |
| OpenDOSM | `wages_education`, `wages_certificate`, `wages_occupation`, `wages_state`, `formal_wages_percentile` |
| OpenDOSM | `cpi_state` |
| BNM | `opr_decisions` |

All data is open: DOSM is CC BY 4.0; BNM data follows its terms of use.

## Method

- **SRU rate** = underemployed tertiary-educated workers ÷ employed tertiary-educated workers.
- **Persons** are reported in thousands.
- **Real wage** = nominal median wage ÷ (state CPI ÷ 100), with CPI 2010 = 100.
- **Salary percentile** is interpolated from the published p10–p90 formal wage distribution, then extended linearly at the tails.
- **Mismatch risk** uses the SRU rate for the selected age group. It applies only to tertiary-educated workers.

## Stack

- Python ETL (pandas, requests) → SQLite (`data/kerja_mismatch.db.gz`, ~0.1 MB)
- Streamlit + Plotly
- Custom CSS with Inter/Poppins and a teal theme
- Streamlit Community Cloud / Docker ready

## Run

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt

python -m etl.build            # build the database from OpenDOSM + BNM
streamlit run streamlit_app.py
```

Open <http://127.0.0.1:8501>.

Or use `.\run.ps1` (defaults to port 8502).

## Deploy

### Streamlit Community Cloud

1. Push this repo to GitHub.
2. <https://share.streamlit.io> → **Create app**.
3. Repository `WalBol/kerja-mismatch`, branch `master`, main file `streamlit_app.py`.
4. Deploy.

The database is shipped compressed and restored automatically on first run.

### Docker

```powershell
docker build -t kerja-mismatch .
docker run --rm -p 8502:8501 kerja-mismatch
```

## Caveats

- SRU is published **nationally**, not by state or district.
- Wage data is **annual and nominal**; CPI is monthly and state-level.
- Occupation categories are broad national classifications.
- The personal check is a benchmark, not financial or career advice.
- Underemployment is not the same as unemployment or gig work.
