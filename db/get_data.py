import psycopg2
import psycopg2.pool
from dotenv import load_dotenv
import os
import pandas as pd
import datetime

# Load environment variables from .env
load_dotenv()

# Fetch variables
USER = os.getenv("user")
PASSWORD = os.getenv("password")
HOST = os.getenv("host")
PORT = os.getenv("port")
DBNAME = os.getenv("dbname")

# Connection pool
pool = psycopg2.pool.SimpleConnectionPool(1, 10,
        user=USER,
        password=PASSWORD,
        host=HOST,
        port=PORT,
        dbname=DBNAME
    )

def get_forecast_method(sku_uuid: str) :
    try:
        connection = pool.getconn()
        # Create a cursor to execute SQL queries
        cursor = connection.cursor()

        # Example query
        cursor.execute("SELECT method FROM sku_list WHERE sku_uuid = %s;", (sku_uuid,))
        result = cursor.fetchone()

        # Close the cursor
        cursor.close()
        pool.putconn(connection)
        return result[0]
    except Exception as e:
        print(f"Failed to get method: {e}")

def get_skus_from_dataset(dataset: int) :
    try:
        connection = pool.getconn()
        # Create a cursor to execute SQL queries
        cursor = connection.cursor()

        # Example query
        cursor.execute("SELECT sku_uuid FROM sku_list WHERE dataset = %s;", (dataset,))
        result = cursor.fetchall()

        # Close the cursor
        cursor.close()
        pool.putconn(connection)
        return [t[0] for t in result]
    except Exception as e:
        print(f"Failed to get SKUs: {e}")

def fetch_sales_by_sku(sku_uuid: str) -> pd.DataFrame:
    try:
        connection = pool.getconn()
        # Create a cursor to execute SQL queries
        cursor = connection.cursor()

        # Example query
        cursor.execute("SELECT date, sku, amount FROM sales_history WHERE sku_uuid = %s;", (sku_uuid,))
        result = cursor.fetchall()

        df = pd.DataFrame(
        result,
        columns=['date', 'sku', 'quantity']
        )

        df['date'] = pd.to_datetime(df['date']).dt.date

        # Close the cursor
        cursor.close()
        pool.putconn(connection)
        return df
    except Exception as e:
        print(f"Failed to fetch sales: {e}")
