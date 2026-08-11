import requests
import pandas as pd
import psycopg2
from io import StringIO

DB_CONFIG = {
    "host": "localhost",
    "database": "stock_analysis",
    "user": "stock_user",
    "password": "password123",
    "port": 5432
}

CSV_URL = "https://archives.nseindia.com/content/equities/EQUITY_L.csv"


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def download_nse_equity_list():

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    response = requests.get(CSV_URL, headers=headers)

    df = pd.read_csv(StringIO(response.text))

    return df


def insert_companies(df):

    conn = get_connection()
    cur = conn.cursor()

    for _, row in df.iterrows():

        symbol = row["SYMBOL"]
        company_name = row["NAME OF COMPANY"]
        isin = row[" ISIN NUMBER"]

        cur.execute(
            """
            INSERT INTO companies(symbol, company_name, sector_id, market_cap_category, isin)
            VALUES (%s,%s,%s,%s,%s)
            ON CONFLICT (symbol) DO NOTHING
            """,
            (
                symbol,
                company_name,
                None,  # sector unknown initially
                None,  # market cap unknown
                isin
            )
        )

    conn.commit()

    cur.close()
    conn.close()


def main():

    print("Downloading NSE equity universe...")

    df = download_nse_equity_list()

    print("Total companies:", len(df))

    insert_companies(df)

    print("Companies inserted successfully")


if __name__ == "__main__":
    main()