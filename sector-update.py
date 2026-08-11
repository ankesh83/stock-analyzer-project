import requests
import psycopg2
import time

DB_CONFIG = {
    "host": "localhost",
    "database": "stock_analysis",
    "user": "stock_user",
    "password": "password123",
    "port": 5432
}

headers = {
    "User-Agent": "Mozilla/5.0"
}


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def get_sectors():

    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, sector_name
        FROM sectors
        WHERE type = 'NSE'
    """)

    sectors = cur.fetchall()

    cur.close()
    conn.close()

    return sectors


def fetch_sector_companies(sector_name, session):

    sector_encoded = sector_name.replace(" ", "%20")

    url = f"https://www.nseindia.com/api/equity-stockIndices?index={sector_encoded}"
    print("url: ", url)
    response = session.get(url, headers=headers)

    data = response.json()
    print("data: ", data)

    return data["data"]


def update_company_sector(cur, symbol, sector_id):

    cur.execute(
        """
        UPDATE companies
        SET sector_id = %s
        WHERE symbol = %s
        """,
        (sector_id, symbol)
    )


def main():

    sectors = get_sectors()

    conn = get_connection()
    cur = conn.cursor()

    session = requests.Session()

    # NSE requires cookie initialization
    session.get("https://www.nseindia.com", headers=headers)

    for sector_id, sector_name in sectors:

        print("Processing sector:", sector_name)

        try:

            companies = fetch_sector_companies(sector_name, session)
            print("companies: ", companies)
            for c in companies:

                symbol = c["symbol"]

                update_company_sector(cur, symbol, sector_id)

            conn.commit()

        except Exception as e:
            print("Error:", e)

        time.sleep(1)

    cur.close()
    conn.close()


if __name__ == "__main__":
    main()