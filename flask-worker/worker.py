from flask import Flask
from rabbitmq_consumer import start_consuming
import threading

app = Flask(__name__)


@app.route('/')
def index():
    return {
        "service": "Flask Worker - RabbitMQ Consumer",
        "status": "running",
        "description": "Listening to RabbitMQ and writing logs to Elasticsearch"
    }


@app.route('/health')
def health():
    return {"status": "healthy"}


def start_worker():
    """RabbitMQ consumer'ı başlat"""
    print("Starting RabbitMQ consumer...")
    start_consuming()


if __name__ == '__main__':
    # RabbitMQ consumer'ı ayrı thread'de başlat
    consumer_thread = threading.Thread(target=start_worker, daemon=True)
    consumer_thread.start()
    
    # Flask uygulamasını başlat
    app.run(host='0.0.0.0', port=5000, debug=False)
