# src/extract_tickets.py

from pathlib import Path
from azure.storage.blob import ContainerClient
from azure.core.exceptions import HttpResponseError

# Bronze layer folder
BRONZE_DIR = Path("data") / "bronze"
BRONZE_DIR.mkdir(parents=True, exist_ok=True)

# SAS URL for the CONTAINER (not a single file)
CONTAINER_URL = (
    "https://jafshop.blob.core.windows.net/jafshop-tickets-jsonl?"
    "sp=rl&st=2025-10-31T10:19:26Z&se=2025-11-15T18:34:26Z&sv=2024-11-04&sr=c&"
    "sig=EuOUuV8x5p6iSHZP3wDvbgw1tWHScn2eBLKdBDB0b0w%3D"
)


def download_support_tickets() -> None:
    """
    Download the support tickets JSONL file from Azure Blob Storage
    using the official Azure Blob SDK and store it in the bronze layer.

    Output:
        data/bronze/support_tickets.jsonl
    """
    print("Connecting to Azure Blob container...")

    try:
        container = ContainerClient.from_container_url(CONTAINER_URL)
    except ValueError as e:
        print(f"Invalid container URL: {e}")
        return

    try:
        blobs = list(container.list_blobs())
    except HttpResponseError as e:
        print("Failed to list blobs in the container.")
        print(f"Details: {e}")
        return

    if not blobs:
        print("No blobs found in the container.")
        return

    # Prefer a JSONL file if present
    jsonl_blobs = [b for b in blobs if b.name.lower().endswith(".jsonl")]
    if jsonl_blobs:
        target_blob = jsonl_blobs[0]
    else:
        # Fallback: first blob in the container
        target_blob = blobs[0]

    blob_name = target_blob.name
    print(f"Found blob: {blob_name}")

    # Get a BlobClient for that blob
    blob_client = container.get_blob_client(blob_name)

    output_path = BRONZE_DIR / "support_tickets.jsonl"
    print(f"Downloading blob to {output_path} ...")

    try:
        download_stream = blob_client.download_blob()
        data = download_stream.readall()
    except HttpResponseError as e:
        print("Failed to download blob from Azure.")
        print(f"Details: {e}")
        return

    with open(output_path, "wb") as f:
        f.write(data)

    print("Download completed.")


if _name_ == "_main_":
    download_support_tickets()