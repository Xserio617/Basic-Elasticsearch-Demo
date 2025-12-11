import pika
import json
import os
import time
from elasticsearch import Elasticsearch


def get_rabbitmq_connection():
    """RabbitMQ bağlantısı kur"""
    rabbitmq_host = os.getenv("RABBITMQ_HOST", "rabbitmq")
    rabbitmq_port = int(os.getenv("RABBITMQ_PORT", "5672"))
    
    max_retries = 10
    retry_delay = 5
    
    for attempt in range(max_retries):
        try:
            credentials = pika.PlainCredentials('guest', 'guest')
            parameters = pika.ConnectionParameters(
                host=rabbitmq_host,
                port=rabbitmq_port,
                credentials=credentials,
                heartbeat=600,
                blocked_connection_timeout=300
            )
            connection = pika.BlockingConnection(parameters)
            print(f"✓ Connected to RabbitMQ at {rabbitmq_host}:{rabbitmq_port}")
            return connection
        except Exception as e:
            if attempt < max_retries - 1:
                print(f"⏳ Waiting for RabbitMQ... ({attempt + 1}/{max_retries})")
                time.sleep(retry_delay)
            else:
                raise e


def get_es_client():
    """Elasticsearch client oluştur"""
    es_host = os.getenv("ELASTICSEARCH_HOST", "elasticsearch")
    es_port = int(os.getenv("ELASTICSEARCH_PORT", "9200"))
    
    max_retries = 10
    retry_delay = 5
    
    for attempt in range(max_retries):
        try:
            es = Elasticsearch(
                [f"http://{es_host}:{es_port}"],
                basic_auth=None,
                verify_certs=False,
                max_retries=3,
                retry_on_timeout=True
            )
            
            # Bağlantıyı test et
            if es.ping():
                print(f"✓ Connected to Elasticsearch at {es_host}:{es_port}")
                
                # Index oluştur (yoksa)
                if not es.indices.exists(index="logs"):
                    es.indices.create(
                        index="logs",
                        body={
                            "mappings": {
                                "properties": {
                                    "message": {"type": "text"},
                                    "level": {"type": "keyword"},
                                    "timestamp": {"type": "date"}
                                }
                            }
                        }
                    )
                    print("✓ Created 'logs' index in Elasticsearch")
                
                return es
        except Exception as e:
            if attempt < max_retries - 1:
                print(f"⏳ Waiting for Elasticsearch... ({attempt + 1}/{max_retries})")
                time.sleep(retry_delay)
            else:
                raise e


def save_to_elasticsearch(es_client, log_data):
    """Log verisini Elasticsearch'e kaydet"""
    try:
        es_client.index(index="logs", document=log_data)
        print(f"✓ Saved to Elasticsearch: {log_data['message']}")
        return True
    except Exception as e:
        print(f"✗ Error saving to Elasticsearch: {str(e)}")
        return False


def callback(ch, method, properties, body):
    """
    RabbitMQ'dan mesaj geldiğinde çalışacak fonksiyon (Consumer)
    """
    try:
        # Mesajı decode et
        log_data = json.loads(body.decode())
        print(f"\n[←] Received from RabbitMQ: {log_data}")
        
        # Elasticsearch client'ı al
        es_client = get_es_client()
        
        # Elasticsearch'e kaydet
        success = save_to_elasticsearch(es_client, log_data)
        
        if success:
            # Mesajı başarıyla işlediğimizi bildir
            ch.basic_ack(delivery_tag=method.delivery_tag)
        else:
            # Hata varsa mesajı tekrar kuyruğa koy
            ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)
            
    except Exception as e:
        print(f"✗ Error processing message: {str(e)}")
        # Hata durumunda mesajı tekrar kuyruğa koy
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=True)


def start_consuming():
    """
    Flask worker: RabbitMQ'dan sürekli mesaj dinle
    """
    try:
        connection = get_rabbitmq_connection()
        channel = connection.channel()
        
        # Queue'yu declare et
        queue_name = "log_queue"
        channel.queue_declare(queue=queue_name, durable=True)
        
        # Fair dispatch - her worker'a aynı anda sadece 1 mesaj
        channel.basic_qos(prefetch_count=1)
        
        # Consumer'ı başlat
        channel.basic_consume(
            queue=queue_name,
            on_message_callback=callback,
            auto_ack=False  # Manuel acknowledgment
        )
        
        print(f'\n🎧 Flask Worker listening on RabbitMQ queue: {queue_name}')
        print('⏳ Waiting for messages. To exit press CTRL+C\n')
        
        # Mesajları dinlemeye başla
        channel.start_consuming()
        
    except KeyboardInterrupt:
        print('\n👋 Stopping consumer...')
        try:
            channel.stop_consuming()
            connection.close()
        except:
            pass
    except Exception as e:
        print(f"✗ Consumer error: {str(e)}")
        time.sleep(5)
        # Hata durumunda tekrar dene
        start_consuming()
