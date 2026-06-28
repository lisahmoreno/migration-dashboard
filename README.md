# Migration Progress Dashboard

## What is it?
A Streamlit dashboard that shows the progress of a large hotel-data migration between
two platforms — built so Product and Management can see status at a glance.

> Portfolio note: this copy ships with **generated test data** (`generate_testdata.py`).
> Real database credentials and live data have been removed.

## Dashboard sections
1. **Overview** – Headline metrics: queue size, complete / partial / pending + progress bar
2. **Import status detail** – Table of all hotels, colour-coded (green / yellow / red)
3. **Import freshness** – How current the data is (hotel data <24h, offers <12h, availability <6h)
4. **Timeline** – Per-day bar chart + cumulative area chart

## Run it (on test data)
```bash
pip install -r requirements.txt
python generate_testdata.py      # creates a data/ folder of fake records
streamlit run app.py
```

## Tech stack
- Python 3.10+
- Streamlit
- mysql-connector-python
- python-dotenv
- pandas

## Architecture notes
- **Dual-mode:** runs on live database queries when configured, with an automatic
  fallback to local CSV files (this is the mode the portfolio copy uses).
- **Auto-refresh:** data is re-cached on an interval (`st.cache_data(ttl=300)`).
- Database connection settings are read from a `.env` file — see `.env.example` for the
  shape (no real values included).
