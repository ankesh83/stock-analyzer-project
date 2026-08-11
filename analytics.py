
from db import get_connection

def top_gainers():
    conn = get_connection()
    cur = conn.cursor()

    query = '''
    SELECT
        c.symbol,
        p.close,
        prev.close,
        ((p.close - prev.close) / prev.close) * 100 AS gain_percent
    FROM price_history p
    JOIN price_history prev
        ON p.company_id = prev.company_id
        AND prev.trade_date = p.trade_date - INTERVAL '1 day'
    JOIN companies c
        ON c.id = p.company_id
    ORDER BY gain_percent DESC
    LIMIT 10;
    '''

    cur.execute(query)
    rows = cur.fetchall()

    for row in rows:
        print(row)

    cur.close()
    conn.close()

if __name__ == "__main__":
    top_gainers()
