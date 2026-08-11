import requests
import psycopg2

# DB configuration
DB_CONFIG = {
    "host": "localhost",
    "database": "stock_analysis",
    "user": "stock_user",
    "password": "password123",
    "port": 5432
}


def get_db_connection():
    return psycopg2.connect(**DB_CONFIG)


def fetch_nse_indices():

    url = "https://www.nseindia.com/api/allIndices"

    headers = {
        "User-Agent": "Mozilla/5.0",
        "Accept": "application/json"
    }

    session = requests.Session()

    # NSE requires a first call to main page to set cookies
    session.get("https://www.nseindia.com", headers=headers)

    response = session.get(url, headers=headers)

    data = response.json()

    nifty_indices = []

    for item in data["data"]:

        index_name = item["index"]

        if "NIFTY" in index_name:
            nifty_indices.append(index_name)

    return nifty_indices


def insert_sectors(sectors):

    conn = get_db_connection()
    cur = conn.cursor()

    for sector in sectors:

        cur.execute(
            """
            INSERT INTO sectors(sector_name)
            VALUES (%s)
            ON CONFLICT (sector_name) DO NOTHING
            """,
            (sector,)
        )

    conn.commit()

    cur.close()
    conn.close()


if __name__ == "__main__":

    sectors = fetch_nse_indices()

    print("Fetched sectors:", sectors)

    insert_sectors(sectors)

    print("Sectors inserted successfully.")