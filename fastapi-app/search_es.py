from rabbitmq_producer import get_all_logs as get_stored_logs
from typing import List, Dict

def search_logs(query: str, size: int = 100) -> List[Dict]:
    """
    In-memory log storage'da arama yap
    (Elasticsearch yerine geçici çözüm)
    """
    try:
        all_logs = get_stored_logs()
        
        if not query:
            return all_logs[-size:] if len(all_logs) > size else all_logs
        
        # Basit string arama
        query_lower = query.lower()
        results = []
        
        for log in all_logs:
            message = log.get('message', '').lower()
            level = log.get('level', '').lower()
            
            if query_lower in message or query_lower in level:
                results.append(log)
        
        # Son eklenenler önce gelsin
        results.reverse()
        
        return results[-size:] if len(results) > size else results
        
    except Exception as e:
        print(f"Search error: {str(e)}")
        return []

def get_all_logs(size: int = 100) -> List[Dict]:
    """Tüm logları getir"""
    try:
        all_logs = get_stored_logs()
        # Son eklenenler önce gelsin
        all_logs.reverse()
        return all_logs[-size:] if len(all_logs) > size else all_logs
    except Exception as e:
        print(f"Error fetching logs: {str(e)}")
        return []
