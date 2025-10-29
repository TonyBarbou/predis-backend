from db.push_data import push_data
from db.get_data import get_skus_from_dataset, fetch_sales_by_sku
from db.get_data import get_forecast_method
from forecast.forecast import forecast_dispatch
from forecast.analysis import suggest_horizon
import uuid
import concurrent.futures
import logging

# Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def forecast_dispatch_tuple(args):
    method, df, sku_uuid, dataset, uuid_gen, horizon = args
    return forecast_dispatch(method, df, sku_uuid, dataset, uuid_gen, horizon)

def forecast_main(dataset: int, horizon: int = 7) :
    uuid_gen = uuid.uuid4()
    sku_forecast_results = []
    skus_uuids = get_skus_from_dataset(dataset)
    # Batch fetch all data
    skus_data = {sku: fetch_sales_by_sku(sku) for sku in skus_uuids}
    tasks = [(get_forecast_method(sku_uuid), skus_data[sku_uuid], sku_uuid, dataset, str(uuid_gen), horizon) for sku_uuid in skus_uuids]

    with concurrent.futures.ProcessPoolExecutor(max_workers=4) as executor:
        results = list(executor.map(forecast_dispatch_tuple, tasks))

    for result in results:
        sku_forecast_results.extend(result)

    logging.info(f"Forecasted {len(skus_uuids)} SKUs with horizon {horizon} in run {uuid_gen}")
    return tuple(sku_forecast_results), str(uuid_gen), dataset

if __name__ == "__main__":
    # Run analysis first to set methods (optional, comment out after first run)
    # from forecast.analysis import analyze_skus_for_best_method
    # analyze_skus_for_best_method(1)

    # Suggest horizon
    suggested_horizon = suggest_horizon(1, get_skus_from_dataset(1)[0])  # For first SKU as example
    print(f"Suggested horizon: {suggested_horizon}")

    forecast_result, uuid_gen, dataset = forecast_main(1, horizon=suggested_horizon)

    push_data(forecast_result, uuid_gen, dataset)
