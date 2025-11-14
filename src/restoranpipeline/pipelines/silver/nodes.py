# src/restoran_pipeline/pipelines/silver/nodes.py

import pandas as pd
from typing import Dict

def clean_jaffle_csv(data_raw: pd.DataFrame, table_name: str) -> pd.DataFrame:
    """
    Performs basic cleaning, renaming, and type conversion for Jaffle Shop CSV data.
    
    Args:
        data_raw: The raw DataFrame (customers, orders, or payments).
        table_name: The name of the table for specific cleaning logic.
        
    Returns:
        The cleaned and standardized DataFrame.
    """
    df = data_raw.copy()
    
    # Standardize column names (lowercase and underscore)
    df.columns = df.columns.str.lower()
    df.columns = df.columns.str.replace(' ', '_')

    # Specific cleaning based on the table
    if table_name == "customers":
        # Rename 'id' to 'customer_id' for clarity in the silver layer
        if 'id' in df.columns:
            df = df.rename(columns={'id': 'customer_id'})
            
    elif table_name == "orders":
        # Ensure date columns are correct
        if 'order_date' in df.columns:
            df['order_date'] = pd.to_datetime(df['order_date'], errors='coerce')
        if 'id' in df.columns:
            df = df.rename(columns={'id': 'order_id'})
            
    elif table_name == "payments":
        # Convert amount to a proper currency format (e.g., from cents to dollars)
        if 'amount' in df.columns:
            # Assuming 'amount' is in cents and needs conversion to dollars
            df['amount'] = df['amount'] / 100.0
        if 'id' in df.columns:
            df = df.rename(columns={'id': 'payment_id'})
        if 'order_id' not in df.columns and 'orderid' in df.columns: # Handle case mismatch
             df = df.rename(columns={'orderid': 'order_id'})

    # Remove duplicates
    df = df.drop_duplicates()
    
    return df

def flatten_and_clean_tickets(support_tickets_raw: pd.DataFrame) -> pd.DataFrame:
    """
    Reads the JSONL support ticket data from Azure, flattens it, and links it
    to a primary key (e.g., order_id, assuming it exists within the JSON structure).
    
    Args:
        support_tickets_raw: The raw DataFrame read from Azure JSONL.
        
    Returns:
        The cleaned, flattened, and standardized support tickets DataFrame.
    """
    # Placeholder for flattening logic. 
    # Real-world JSON/JSONL flattening requires knowledge of the nested structure.
    # For now, we assume simple renaming and basic cleaning.
    
    df = support_tickets_raw.copy()
    
    # Example cleaning: ensure column types, handle missing/nulls
    df.columns = df.columns.str.lower()
    df.columns = df.columns.str.replace(' ', '_')
    
    # Placeholder: Assuming a column named 'associated_order_id' links to the orders
    if 'associated_order_id' in df.columns:
        df = df.rename(columns={'associated_order_id': 'order_id'})
    
    # Drop rows where critical linkage (order_id) is missing
    df = df.dropna(subset=['order_id']) 
    
    return df