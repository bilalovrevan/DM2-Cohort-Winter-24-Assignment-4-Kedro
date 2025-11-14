# src/restoran_pipeline/pipelines/silver/pipeline.py

from kedro.pipeline import Pipeline, node
from .nodes import clean_jaffle_csv, flatten_and_clean_tickets

def create_pipeline(**kwargs) -> Pipeline:
    """
    Creates the Silver (Intermediate) data cleansing pipeline.
    This pipeline reads raw data, performs cleaning, type conversion, 
    and outputs standardized Parquet files.
    """
    return Pipeline(
        [
            # 1. Clean Customers Data
            node(
                func=clean_jaffle_csv,
                inputs=["customers_raw", "table_name_customers"],
                outputs="customers_silver",
                name="clean_customers_node",
            ),
            # 2. Clean Orders Data
            node(
                func=clean_jaffle_csv,
                inputs=["orders_raw", "table_name_orders"],
                outputs="orders_silver",
                name="clean_orders_node",
            ),
            # 3. Clean Payments Data
            node(
                func=clean_jaffle_csv,
                inputs=["payments_raw", "table_name_payments"],
                outputs="payments_silver",
                name="clean_payments_node",
            ),
            # 4. Clean and Flatten Support Tickets Data (from Azure)
            node(
                func=flatten_and_clean_tickets,
                inputs="support_tickets_raw",
                outputs="support_tickets_silver",
                name="clean_support_tickets_node",
            ),
        ]
    )