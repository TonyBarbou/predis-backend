import warnings
from db.get_data import fetch_sales_by_sku
import numpy as np
import pandas as pd
from sktime.forecasting.naive import NaiveForecaster
from sktime.forecasting.theta import ThetaForecaster
from sktime.forecasting.ets import AutoETS
from sktime.forecasting.arima import AutoARIMA
from sktime.forecasting.tbats import TBATS
from sktime.forecasting.compose import EnsembleForecaster, TransformedTargetForecaster
from sktime.transformations.series.detrend import Detrender
from sktime.transformations.series.scaledasinh import ScaledAsinhTransformer
from sktime.forecasting.base import ForecastingHorizon

from sktime.transformations.series.impute import Imputer

# hide warnings
warnings.filterwarnings("ignore")

def forecast_dispatch(method: int, df: pd.DataFrame, sku: str, dataset: int, uuid_gen: str, horizon: int = 7):
    try:
        if method == 1:
            return method1_naive(df, sku, dataset, uuid_gen, horizon)
        elif method == 2:
            return method2_seasonal_naive(df, sku, dataset, uuid_gen, horizon)
        elif method == 3:
            return method3_theta(df, sku, dataset, uuid_gen, horizon)
        elif method == 4:
            return method4_autoets(df, sku, dataset, uuid_gen, horizon)
        elif method == 5:
            return method5_autoarima(df, sku, dataset, uuid_gen, horizon)
        elif method == 6:
            return method6_tbats(df, sku, dataset, uuid_gen, horizon)
        elif method == 7:
            return method7_advanced_arima(df, sku, dataset, uuid_gen, horizon)
        elif method == 8:
            return method8_ensemble(df, sku, dataset, uuid_gen, horizon)
        else:
            return method1_naive(df, sku, dataset, uuid_gen, horizon)
    except Exception as e:
        print(f"Method {method} failed for SKU {sku}: {e}. Falling back to naive.")
        return method1_naive(df, sku, dataset, uuid_gen, horizon)

# Helper function to prepare data
def prepare_data(input_df: pd.DataFrame):
    input_df["date"] = pd.to_datetime(input_df["date"])
    input_df = input_df.drop("sku", axis=1).set_index("date")
    y = input_df["quantity"].asfreq("D").ffill()
    # Basic preprocess
    imputer = Imputer(method="ffill")
    y = imputer.fit_transform(y)
    # Remove outliers manually (simple z-score approach)
    mean = y.mean()
    std = y.std()
    if std > 0:
        z_scores = np.abs((y - mean) / std)
        y = y.where(z_scores < 3, mean)
    # Ensure all values are positive (required for some forecasters)
    if (y <= 0).any():
        y = y - y.min() + 1  # Shift to positive
    y = y.to_period("D")
    return y

def method1_naive(df: pd.DataFrame, sku: str, dataset: int, uuid_gen: str, horizon: int):
    y = prepare_data(df.copy())
    forecaster = NaiveForecaster(strategy="last")
    forecaster.fit(y)
    start_date = y.index[-1] + 1  # Next period
    fh = ForecastingHorizon(pd.period_range(start_date, periods=horizon, freq="D"), is_relative=False)
    pred = forecaster.predict(fh)
    pred = pred.to_frame(name="quantity_pred")
    pred["uuid_gen"] = str(uuid_gen)
    pred["unique_id"] = [f"{uuid_gen}_{sku}_{i}" for i in range(horizon)]
    pred["dataset"] = dataset
    pred["fh"] = pred.index.astype(str)
    pred["sku_identifier"] = sku
    return list(pred.itertuples(index=False, name=None))

def method2_seasonal_naive(df: pd.DataFrame, sku: str, dataset: int, uuid_gen: str, horizon: int):
    y = prepare_data(df.copy())
    forecaster = NaiveForecaster(strategy="last", sp=7)
    forecaster.fit(y)
    start_date = y.index[-1] + 1  # Next period
    fh = ForecastingHorizon(pd.period_range(start_date, periods=horizon, freq="D"), is_relative=False)
    pred = forecaster.predict(fh)
    pred = pred.to_frame(name="quantity_pred")
    pred["uuid_gen"] = str(uuid_gen)
    pred["unique_id"] = [f"{uuid_gen}_{sku}_{i}" for i in range(horizon)]
    pred["dataset"] = dataset
    pred["fh"] = pred.index.astype(str)
    pred["sku_identifier"] = sku
    return list(pred.itertuples(index=False, name=None))

def method3_theta(df: pd.DataFrame, sku: str, dataset: int, uuid_gen: str, horizon: int):
    y = prepare_data(df.copy())
    # Simplified theta without complex transforms to avoid multiplicative issues
    forecaster = ThetaForecaster(sp=7, deseasonalize=True)
    forecaster.fit(y)
    start_date = y.index[-1] + 1  # Next period
    fh = ForecastingHorizon(pd.period_range(start_date, periods=horizon, freq="D"), is_relative=False)
    pred = forecaster.predict(fh)
    pred = pred.to_frame(name="quantity_pred")
    pred["uuid_gen"] = str(uuid_gen)
    pred["unique_id"] = [f"{uuid_gen}_{sku}_{i}" for i in range(horizon)]
    pred["dataset"] = dataset
    pred["fh"] = pred.index.astype(str)
    pred["sku_identifier"] = sku
    return list(pred.itertuples(index=False, name=None))

def method4_autoets(df: pd.DataFrame, sku: str, dataset: int, uuid_gen: str, horizon: int):
    y = prepare_data(df.copy())
    forecaster = AutoETS(auto=True, sp=7, n_jobs=4, suppress_warnings=True)
    forecaster.fit(y)
    start_date = y.index[-1] + 1  # Next period
    fh = ForecastingHorizon(pd.period_range(start_date, periods=horizon, freq="D"), is_relative=False)
    pred = forecaster.predict(fh)
    pred = pred.to_frame(name="quantity_pred")
    pred["uuid_gen"] = str(uuid_gen)
    pred["unique_id"] = [f"{uuid_gen}_{sku}_{i}" for i in range(horizon)]
    pred["dataset"] = dataset
    pred["fh"] = pred.index.astype(str)
    pred["sku_identifier"] = sku
    return list(pred.itertuples(index=False, name=None))

def method5_autoarima(df: pd.DataFrame, sku: str, dataset: int, uuid_gen: str, horizon: int):
    y = prepare_data(df.copy())
    forecaster = AutoARIMA(sp=7, suppress_warnings=True)
    forecaster.fit(y)
    start_date = y.index[-1] + 1  # Next period
    fh = ForecastingHorizon(pd.period_range(start_date, periods=horizon, freq="D"), is_relative=False)
    pred = forecaster.predict(fh)
    pred = pred.to_frame(name="quantity_pred")
    pred["uuid_gen"] = str(uuid_gen)
    pred["unique_id"] = [f"{uuid_gen}_{sku}_{i}" for i in range(horizon)]
    pred["dataset"] = dataset
    pred["fh"] = pred.index.astype(str)
    pred["sku_identifier"] = sku
    return list(pred.itertuples(index=False, name=None))

def method6_tbats(df: pd.DataFrame, sku: str, dataset: int, uuid_gen: str, horizon: int):
    y = prepare_data(df.copy())
    forecaster = TBATS(sp=7, use_trend=True, use_damped_trend=False, use_box_cox=False)
    forecaster.fit(y)
    start_date = y.index[-1] + 1  # Next period
    fh = ForecastingHorizon(pd.period_range(start_date, periods=horizon, freq="D"), is_relative=False)
    pred = forecaster.predict(fh)
    pred = pred.to_frame(name="quantity_pred")
    pred["uuid_gen"] = str(uuid_gen)
    pred["unique_id"] = [f"{uuid_gen}_{sku}_{i}" for i in range(horizon)]
    pred["dataset"] = dataset
    pred["fh"] = pred.index.astype(str)
    pred["sku_identifier"] = sku
    return list(pred.itertuples(index=False, name=None))

def method7_advanced_arima(df: pd.DataFrame, sku: str, dataset: int, uuid_gen: str, horizon: int):
    # Advanced ARIMA variant: allows differencing, broader search
    y = prepare_data(df.copy())
    forecaster = AutoARIMA(sp=7, suppress_warnings=True, stepwise=True)
    forecaster.fit(y)
    start_date = y.index[-1] + 1
    fh = ForecastingHorizon(pd.period_range(start_date, periods=horizon, freq="D"), is_relative=False)
    pred = forecaster.predict(fh)
    pred = pred.to_frame(name="quantity_pred")
    pred["uuid_gen"] = str(uuid_gen)
    pred["unique_id"] = [f"{uuid_gen}_{sku}_{i}" for i in range(horizon)]
    pred["dataset"] = dataset
    pred["fh"] = pred.index.astype(str)
    pred["sku_identifier"] = sku
    return list(pred.itertuples(index=False, name=None))

def method8_ensemble(df: pd.DataFrame, sku: str, dataset: int, uuid_gen: str, horizon: int):
    y = prepare_data(df.copy())
    ensemble = EnsembleForecaster([
        ("ets",   AutoETS(auto=True, sp=7, n_jobs=4, suppress_warnings=True)),
        ("arima", AutoARIMA(sp=7, suppress_warnings=True)),
        ("theta", ThetaForecaster(sp=7)),
        ("tbats", TBATS(sp=7, use_box_cox=False, use_trend=True, use_damped_trend=False)),
    ], weights=[0.25, 0.25, 0.25, 0.25])

    pipe = TransformedTargetForecaster(steps=[
        ("scaledasinh", ScaledAsinhTransformer()),
        ("detrend", Detrender(forecaster=AutoETS(auto=True, sp=7, n_jobs=4))),
        ("ens", ensemble)
    ])
    pipe.fit(y)
    start_date = y.index[-1] + 1  # Next period
    fh = ForecastingHorizon(pd.period_range(start_date, periods=horizon, freq="D"), is_relative=False)
    pred = pipe.predict(fh)
    pred = pred.to_frame(name="quantity_pred")
    pred["uuid_gen"] = str(uuid_gen)
    pred["unique_id"] = [f"{uuid_gen}_{sku}_{i}" for i in range(horizon)]
    pred["dataset"] = dataset
    pred["fh"] = pred.index.astype(str)
    pred["sku_identifier"] = sku
    return list(pred.itertuples(index=False, name=None))
