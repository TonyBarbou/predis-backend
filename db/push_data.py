import psycopg2
from psycopg2 import extras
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
pool_push = psycopg2.pool.SimpleConnectionPool(1, 10,
        user=USER,
        password=PASSWORD,
        host=HOST,
        port=PORT,
        dbname=DBNAME
    )

def push_data(to_be_uploaded: tuple, uuid_gen: str, dataset: int):
    try:
        connection = pool_push.getconn()
        # Create a cursor to execute SQL queries
        cursor = connection.cursor()
        
        cursor.execute("INSERT INTO runs (run_id, dataset) VALUES (%s, %s)", (uuid_gen, dataset))
        extras.execute_values(cursor, "INSERT INTO output (quantity,uuid_run,unique_id,dataset,forecast_date, sku_identifier) VALUES %s", to_be_uploaded)
        connection.commit()

        # Close the cursor and return to pool
        cursor.close()
        pool_push.putconn(connection)

        # Save to CSV locally
        save_to_csv(to_be_uploaded, uuid_gen, dataset)

    except Exception as e:
        print(f"Failed to push to DB: {e}")
        # Even if database fails, save locally
        save_to_csv(to_be_uploaded, uuid_gen, dataset)

def save_to_csv(data_tuple, uuid_gen: str, dataset: int):
    """
    Save the tuple data to a local CSV file
    """
    try:
        # Convert tuple to DataFrame
        df = pd.DataFrame(data_tuple, columns=[
            'quantity', 'uuid_run', 'unique_id', 'dataset', 'forecast_date', 'sku_identifier'
        ])
        
        # Create filename with timestamp for uniqueness
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"forecast_output_{uuid_gen}_{dataset}_{timestamp}.csv"
        
        # Create directory if it doesn't exist
        output_dir = "output_data"
        os.makedirs(output_dir, exist_ok=True)
        
        # Full file path
        filepath = os.path.join(output_dir, filename)
        
        # Save to CSV
        df.to_csv(filepath, index=False)
        print(f"Data saved to CSV: {filepath}")
        
        return filepath
        
    except Exception as e:
        print(f"Failed to save CSV: {e}")
        return None
