
# Stock Analyzer (Simple Prototype)

This is a basic Python project that:

1. Fetches stock data from Yahoo Finance
2. Stores data in PostgreSQL
3. Runs a simple analytics query (Top Gainers)

## Setup

1. Install dependencies

pip install -r requirements.txt

2. Configure database connection in config.py

3. Run price ingestion

python fetch_prices.py

4. Run analytics

python analytics.py
