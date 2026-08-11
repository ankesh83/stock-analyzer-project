
import requests
import pandas as pd
from db import get_connection

def fetch_stock_data(symbol):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}.NS?interval=1d&range=6mo"
    response = requests.get(url).json()
    result = response["chart"]["result"][0]

    timestamps = result["timestamp"]
    quote = result["indicators"]["quote"][0]

    df = pd.DataFrame({
        "timestamp": timestamps,
        "open": quote["open"],
        "high": quote["high"],
        "low": quote["low"],
        "close": quote["close"],
        "volume": quote["volume"]
    })

    df["date"] = pd.to_datetime(df["timestamp"], unit="s")
    return df

def store_prices(symbol, company_id):
    df = fetch_stock_data(symbol)

    conn = get_connection()
    cur = conn.cursor()

    for _, row in df.iterrows():
        cur.execute(
            '''
            INSERT INTO price_history
            (company_id, trade_date, open, high, low, close, volume)
            VALUES (%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT DO NOTHING
            ''',
            (
                company_id,
                row["date"].date(),
                row["open"],
                row["high"],
                row["low"],
                row["close"],
                row["volume"]
            )
        )

    conn.commit()
    cur.close()
    conn.close()

if __name__ == "__main__":
    # Example: RELIANCE with company_id = 1
    store_prices("RELIANCE", 1)
