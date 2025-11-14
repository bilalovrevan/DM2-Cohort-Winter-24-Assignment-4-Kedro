from kedro.pipeline import Pipeline, node
from .nodes import download_support_tickets, load_and_transform_tickets # Yeni fonksiyonlarımızı import ediyoruz

def create_pipeline(**kwargs) -> Pipeline:
    return Pipeline(
        [
            # 1. Azure Blob Storage'dan JSONL dosyasını indir
            node(
                func=download_support_tickets,
                inputs=None, # Harici bağımlılık yok (sadece URL koda gömülü)
                # Node'un çıktısı, katalogdaki 'support_tickets_jsonl_local_path' adlı string verisi olacak.
                outputs="support_tickets_jsonl_local_path", 
                name="download_azure_tickets",
                tags=["ingestion", "azure_data"]
            ),
            
            # 2. İndirilen yerel dosyayı yükle ve Temel dönüşümü yap (Bronze Layer)
            node(
                func=load_and_transform_tickets,
                inputs="support_tickets_jsonl_local_path", # Önceki node'un çıktısını kullan
                outputs="support_tickets_bronze",
                name="load_and_clean_tickets",
                tags=["bronze_layer"]
            ),
            
            # ... Diğer node'larınız buraya gelecektir (CSV okuma, birleştirme vb.)
        ]
    )