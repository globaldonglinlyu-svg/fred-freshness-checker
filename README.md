# FRED Freshness Checker

A small Python 3 tool that checks the age of the latest nonmissing observation from a public [FRED](https://fred.stlouisfed.org/) series. It uses the Python standard library and does not need an API key.

```sh
python3 fred_check.py FEDFUNDS CPIAUCSL --max-age 60
```

The result includes the observation date, age in calendar days, source link, and SHA-256 hash of the CSV response. Exit codes: 0 = all fresh; 1 = at least one stale; 2 = an input or retrieval error. Adjust the age limit to match the reporting frequency. Observation dates are not publication timestamps, and the tool does not detect revisions by itself.

It fetches data when invoked and does not store or redistribute datasets. Each series is subject to its source's terms. This project is independent of FRED and the Federal Reserve Bank of St. Louis.
