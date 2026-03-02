# taxi-dlt-pipeline

A data engineering pipeline that ingests NYC taxi trip data from a paginated REST API using [dlt](https://dlthub.com/), stores it in DuckDB, and visualises insights with a [Marimo](https://marimo.io/) notebook.

## Overview

```
REST API (NYC taxi trips)
        │
        ▼
  taxi_pipeline.py   ← dlt pipeline (paginated ingestion)
        │
        ▼
  taxi_pipeline.duckdb  (dataset: nyc_taxi_data / table: nyc_taxi_trips)
        │
        ▼
  taxi_insights_marimo.py  ← interactive Marimo dashboard
```

## Project structure

```
taxi-dlt-pipeline/
├── taxi_pipeline.py          # dlt source + pipeline definition
├── taxi_insights_marimo.py   # Marimo dashboard (ibis + Altair charts)
├── taxi_pipeline.duckdb      # DuckDB database (generated after first run)
├── pyproject.toml
└── README.md
```

## Setup

Requires Python 3.14+. Install dependencies with [uv](https://github.com/astral-sh/uv):

```bash
uv sync
```

## Usage

### 1. Run the pipeline

Fetches all pages from the NYC taxi REST API and loads them into DuckDB:

```bash
uv run python taxi_pipeline.py
```

Progress is logged to the console. The pipeline stops automatically when the API returns an empty page.

### 2. Open the dashboard

```bash
uv run marimo run taxi_insights_marimo.py
```

The dashboard opens in your browser and shows:

- **Total trips** and date range summary
- Trips by payment type (bar chart)
- Average tip percentage by payment type (bar chart)
- Trip distance distribution, capped at 20 miles (histogram)
- Tip vs. fare scatter (sample of 2 000 trips)
- Trips per hour time series

## Data source

The pipeline reads from the Data Engineering Zoomcamp public API:

```
https://us-central1-dlthub-analytics.cloudfunctions.net/data_engineering_zoomcamp_api
```

Pagination is handled by a custom `QueryParamPaginator` that increments a `page` query parameter and halts on an empty response.

## Dependencies

| Package | Purpose |
|---|---|
| `dlt` | Pipeline framework (REST client, DuckDB destination) |
| `marimo` | Reactive notebook / dashboard |
| `ibis` | DataFrame API for querying DuckDB |
| `altair` | Declarative charting |
| `pandas` | DataFrame backend |
| `pyarrow` | Columnar data serialisation |
