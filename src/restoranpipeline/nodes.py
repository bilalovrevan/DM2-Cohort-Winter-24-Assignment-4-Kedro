import pandas as pd
from pathlib import Path
from azure.storage.blob import ContainerClient
from azure.core.exceptions import HttpResponseError
from kedro.io import DataCatalog

# Constants
# SAS URL'den sadece token kısmını alıyoruz ve kodda kullanıyoruz
# NOT: Kedro'da bu URL'yi doğrudan parametrelerden almak daha iyidir.
# Geçici olarak doğrudan koda gömüyoruz.
CONTAINER_URL = (
    "https://jafshop.blob.core.windows.net/jafshop-tickets-jsonl?"
    "sp=rl&st=2025-10-31T10:19:26Z&se=2025-11-15T18:34:26Z&sv=2024-11-04&sr=c&"
    "sig=EuOUuV8x5p6iSHZP3wDvbgw1tWHScn2eBLKdBDB0b0w%3D"
)
    
def download_support_tickets() -> str:
    """
    Azure Blob Storage'dan destek talebi JSONL dosyasını indirir ve 
    yerel Kedro veri klasörüne (data/01_raw) kaydeder.
    
    Returns:
        str: Kaydedilen dosyanın yerel yolu.
    """
    # Kedro'nun varsayılan ham veri klasörünü kullanıyoruz
    RAW_DATA_PATH = Path("data") / "01_raw"
    RAW_DATA_PATH.mkdir(parents=True, exist_ok=True)
    
    output_path = RAW_DATA_PATH / "support_tickets.jsonl"
    print("---------------------------------------------------------")
    print("Connecting to Azure Blob container and downloading file...")
    print(f"Target local path: {output_path}")

    try:
        # 1. ContainerClient oluştur
        container = ContainerClient.from_container_url(CONTAINER_URL)
        
        # 2. Blobları listele (Hangi dosyanın indirileceğini bul)
        blobs = list(container.list_blobs())
        
        if not blobs:
            raise FileNotFoundError("No blobs found in the container.")
        
        # Genellikle JSONL dosyaları istenir, ilk JSONL dosyasını seçeriz
        jsonl_blobs = [b for b in blobs if b.name.lower().endswith(".jsonl")]
        target_blob = jsonl_blobs[0] if jsonl_blobs else blobs[0]
        
        blob_name = target_blob.name
        print(f"Found blob: {blob_name}. Starting download...")
        
        # 3. Blobu indir
        blob_client = container.get_blob_client(blob_name)
        download_stream = blob_client.download_blob()
        data = download_stream.readall()
        
        # 4. Yerel olarak kaydet
        with open(output_path, "wb") as f:
            f.write(data)
            
        print("Download completed successfully!")
        
    except HttpResponseError as e:
        print(f"ERROR: Azure Blob HTTP Hatası: {e}")
        raise
    except Exception as e:
        print(f"ERROR: İndirme sırasında beklenmeyen bir hata oluştu: {e}")
        raise

    # Kedro, bir node'dan dosya yolu döndüğünde bunu otomatik olarak sonraki
    # node'a "data/01_raw/support_tickets.jsonl" olarak iletecektir.
    return str(output_path)

def load_and_transform_tickets(filepath: str) -> pd.DataFrame:
    """
    İndirilen JSONL dosyasını Pandas DataFrame olarak yükler ve temel dönüşümü yapar.
    (Bu node'u asıl pipeline'ınıza bağlayacağız.)
    
    Args:
        filepath: İndirilen dosyanın yerel yolu (önceki node'dan gelir).
        
    Returns:
        pd.DataFrame: İşlenmiş Pandas DataFrame.
    """
    print(f"Loading data from {filepath} and performing transformations...")
    # JSONL'yi yükleme mantığı
    df = pd.read_json(filepath, lines=True)
    
    # Basit bir dönüşüm örneği: sütun adlarını temizleme
    df.columns = df.columns.str.lower().str.replace(' ', '_')
    
    # Gerçek dönüşüm mantığınızı buraya ekleyin (örneğin, zaman damgası işleme)
    
    print(f"Data loaded and processed. Shape: {df.shape}")
    return df