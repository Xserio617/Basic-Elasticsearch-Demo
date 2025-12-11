import json
import os
from datetime import datetime
from typing import List, Dict

# In-memory log storage (RabbitMQ olmadan)
log_storage: List[Dict] = []

def publish_log(log_data: dict) -> bool:
    """
    FastAPI'dan gelen log mesajını in-memory storage'a kaydet
    (RabbitMQ yerine geçici çözüm)
    """
    try:
        # Timestamp ekle
        log_data["timestamp"] = datetime.utcnow().isoformat()
        
        # In-memory storage'a ekle
        log_storage.append(log_data.copy())
        
        print(f" [✓] Log kaydedildi: {log_data['message']}")
        print(f" [i] Toplam log sayısı: {len(log_storage)}")
        
        return True
        
    except Exception as e:
        print(f"Error storing log: {str(e)}")
        return False

def get_all_logs() -> List[Dict]:
    """Tüm logları getir"""
    return log_storage.copy()
