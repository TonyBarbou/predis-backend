import warnings
from db.get_data import get_skus_from_dataset, fetch_sales_by_sku
from db.get_data import get_forecast_method
import psycopg2
from dotenv import load_dotenv
import os
import pandas as pd
import numpy as np
from sktime.forecasting.ets import AutoETS
from sktime.forecasting.arima import AutoARIMA
from sktime.forecasting.theta import ThetaForecaster
from sktime.forecasting.tbats import TBATS
from sktime.forecasting.compose import EnsembleForecaster
from sktime.forecasting.compose import TransformedTargetForecaster
from sktime.transformations.series.detrend import Detrender
from sktime.transformations.series.scaledasinh import ScaledAsinhTransformer
from sktime.forecasting.base import ForecastingHorizon
from sktime.forecasting.naive import NaiveForecaster
from sktime.transformations.series.impute import Imputer

# Simple MAE function
def mean_absolute_error(y_true, y_pred):
    return np.mean(np.abs(y_true - y_pred))
import logging

# Load environment variables
load_dotenv()
USER = os.getenv("user")
PASSWORD = os.getenv("password")
HOST = os.getenv("host")
PORT = os.getenv("port")
DBNAME = os.getenv("dbname")

# Disable warnings
warnings.filterwarnings("ignore")

# Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def get_db_connection():
    return psycopg2.connect(
        user=USER,
        password=PASSWORD,
        host=HOST,
        port=PORT,
        dbname=DBNAME
    )

def analyze_skus_for_best_method(dataset: int):
    skus = get_skus_from_dataset(dataset)
    for sku_uuid in skus:
        try:
            input_df = fetch_sales_by_sku(sku_uuid)
            input_df["date"] = pd.to_datetime(input_df["date"])
            input_df = input_df.drop("sku", axis=1).set_index("date")
            y = input_df["quantity"].asfreq("D").fillna(method="ffill")

            # Preprocess
            y_cleaned = y.copy()
            imputer = Imputer(method="ffill")
            y_cleaned = imputer.fit_transform(y_cleaned)
            # Manual outlier removal
            mean = y_cleaned.mean()
            std = y_cleaned.std()
            if std > 0:
                z_scores = np.abs((y_cleaned - mean) / std)
                y_cleaned = y_cleaned.where(z_scores < 3, mean)
            
            y_cleaned = y_cleaned.to_period("D")

            # Methods with pipelines
            methods = {
                1: ("Enhanced Naive", NaiveForecaster(strategy="mean")),
                2: ("Seasonal Naive", NaiveForecaster(strategy="seasonal_last", sp=7)),
                3: ("Theta", ThetaForecaster(sp=7)),
                4: ("AutoETS", AutoETS(auto=True, sp=7, n_jobs=1)),
                5: ("AutoARIMA", AutoARIMA(sp=7, suppress_warnings=True)),
                6: ("TBATS", TBATS(sp=7, use_box_cox=False, use_trend=True)),
                7: ("Advanced ARIMA", AutoARIMA(sp=7, suppress_warnings=True, stepwise=True)),
                8: ("Ensemble", EnsembleForecaster([
                    ("ets", AutoETS(auto=True, sp=7, n_jobs=1)),
                    ("arima", AutoARIMA(sp=7, suppress_warnings=True)),
                    ("theta", ThetaForecaster(sp=7)),
                    ("tbats", TBATS(sp=7, use_box_cox=False, use_trend=True)),
                ], weights=[0.25, 0.25, 0.25, 0.25]))
            }

            best_method = select_best_method(y_cleaned, methods)
            update_method_in_db(sku_uuid, best_method)
            logging.info(f"Sku {sku_uuid}: Selected method {best_method}")

        except Exception as e:
            logging.error(f"Error analyzing SKU {sku_uuid}: {e}")
            # Fallback to method 1
            update_method_in_db(sku_uuid, 1)

def select_best_method(y, methods):
    wfh = ForecastingHorizon(pd.date_range("2025-07-01", periods=7, freq="D"), is_relative=False)

    # Clustering attempt (optional)
    # km = TimeSeriesKMeans(n_clusters=3, distance="dtw")
    # clusters = km.fit_predict([y]) # Assuming single series per sku, use for grouped

    best_mae = float('inf')
    best_id = 1
    for method_id, (name, forecaster) in methods.items():
        try:
            pipe = TransformedTargetForecaster(steps=[
                ("asinh", ScaledAsinhTransformer()),
                ("detrend", Detrender(forecaster=AutoETS(auto=True, sp=7))),
                ("frcst", forecaster)
            ])
            pipe = pipe if method_id > 3 else forecaster  # Simplify for simple methods

            # Simple MAE on held-out
            if len(y) > 14:
                train = y[:-7]
                test = y[-7:]
                fh = ForecastingHorizon(test.index, is_relative=False)
                pipe.fit(train)
                pred = pipe.predict(fh)
                mae = mean_absolute_error(test, pred)
                if mae < best_mae:
                    best_mae = mae
                    best_id = method_id
        except Exception as e:
            logging.warning(f"Method {name} failed: {e}")

    return best_id

def update_method_in_db(sku_uuid, method):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE sku_list SET method = %s WHERE sku_uuid = %s", (method, sku_uuid))
    conn.commit()
    cursor.close()
    conn.close()

def suggest_horizon(dataset, sku_uuid):
    # Simple suggestion: min(30, data_length / 10)
    data = fetch_sales_by_sku(sku_uuid)
    return min(30, len(data) // 10 or 7)

# Function to run analysis on all SKUs for dataset
# Run via main.py: analyze_skus_for_best_method(1)
