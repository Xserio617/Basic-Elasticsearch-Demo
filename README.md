# Log İşleme Sistemi 📋

RabbitMQ, Elasticsearch, FastAPI ve Flask kullanarak mikroservis tabanlı log işleme sistemi.

## 📐 Sistem Mimarisi

```
┌──────────────┐     RabbitMQ      ┌──────────────┐
│   FastAPI    │ ──────────────►   │    Flask     │
│  (Producer)  │    Mesaj Kuyruğu  │  (Consumer)  │
└──────────────┘                   └──────────────┘
       │                                   │
       │                                   ▼
       │                            ┌──────────────┐
       └───────────────────────────►│Elasticsearch │
                Arama               │   (Logs)     │
                                    └──────────────┘
```

### Bileşenler

- **FastAPI**: Yüksek performanslı async API servisi (Producer)
- **Flask**: Worker servisi, RabbitMQ mesajlarını tüketir (Consumer)
- **RabbitMQ**: Asenkron mesaj kuyruğu sistemi
- **Elasticsearch**: Log saklama ve arama motoru

## 🚀 Kurulum ve Çalıştırma

### Ön Gereksinimler
- Docker Desktop yüklü olmalı
- Docker Compose yüklü olmalı

### Sistemi Başlatma

```powershell
# Tüm servisleri başlat
docker-compose up --build

# Arka planda çalıştırmak için
docker-compose up -d --build
```

### Servisleri Durdurma

```powershell
docker-compose down

# Volume'leri de silmek için (tüm loglar silinir)
docker-compose down -v
```

## 📡 Servis Endpointleri

### FastAPI (Port 8000)
- `http://localhost:8000` - Ana sayfa ve servis bilgisi
- `http://localhost:8000/docs` - Swagger UI (API Dokümantasyonu)
- `http://localhost:8000/log` - Log gönderme (POST)
- `http://localhost:8000/search?q=query` - Log arama (GET)
- `http://localhost:8000/health` - Sağlık kontrolü

### Flask Worker (Port 5000)
- `http://localhost:5000` - Worker durumu
- `http://localhost:5000/health` - Sağlık kontrolü

### RabbitMQ Management UI (Port 15672)
- `http://localhost:15672`
- Kullanıcı: `guest`
- Şifre: `guest`

### Elasticsearch (Port 9200)
- `http://localhost:9200`
- `http://localhost:9200/_cat/indices` - Index listesi
- `http://localhost:9200/logs/_search` - Log arama

## 💡 Kullanım Örnekleri

### 1. Log Gönderme (FastAPI → RabbitMQ)

```powershell
# PowerShell ile
Invoke-RestMethod -Uri "http://localhost:8000/log" -Method POST -Headers @{"Content-Type"="application/json"} -Body '{"message":"User logged in","level":"INFO"}'

# Farklı log seviyeleri
Invoke-RestMethod -Uri "http://localhost:8000/log" -Method POST -Headers @{"Content-Type"="application/json"} -Body '{"message":"Database connection failed","level":"ERROR"}'

Invoke-RestMethod -Uri "http://localhost:8000/log" -Method POST -Headers @{"Content-Type"="application/json"} -Body '{"message":"Cache miss for user_123","level":"WARNING"}'
```

### 2. Log Arama (Elasticsearch)

```powershell
# "logged" kelimesini ara
Invoke-RestMethod -Uri "http://localhost:8000/search?q=logged"

# "error" içeren logları ara
Invoke-RestMethod -Uri "http://localhost:8000/search?q=error"

# "user" içeren logları ara
Invoke-RestMethod -Uri "http://localhost:8000/search?q=user"
```

### 3. Swagger UI ile Test

Tarayıcıda `http://localhost:8000/docs` adresine gidin ve interaktif olarak API'yi test edin.

## 🔄 Sistem Akışı

1. **Log Oluşturma**: Kullanıcı FastAPI'ye log gönderir
   ```json
   POST /log
   {
     "message": "User logged in",
     "level": "INFO"
   }
   ```

2. **Mesaj Kuyruğa Eklenir**: FastAPI logu RabbitMQ'ya yazar

3. **Consumer İşler**: Flask worker RabbitMQ'dan mesajı alır

4. **Elasticsearch'e Kaydedilir**: Flask worker logu Elasticsearch'e yazar

5. **Arama**: FastAPI üzerinden Elasticsearch'te arama yapılabilir
   ```
   GET /search?q=logged
   ```

## 📊 İzleme ve Debug

### Container Logları

```powershell
# Tüm container loglarını görüntüle
docker-compose logs -f

# Belirli bir servisin loglarını görüntüle
docker-compose logs -f fastapi-app
docker-compose logs -f flask-worker
docker-compose logs -f rabbitmq
docker-compose logs -f elasticsearch
```

### RabbitMQ Yönetim Paneli

`http://localhost:15672` adresinden:
- Kuyruktaki mesaj sayısı
- Consumer durumu
- Mesaj oranları

### Elasticsearch Sorguları

```powershell
# Tüm index'leri listele
Invoke-RestMethod -Uri "http://localhost:9200/_cat/indices?v"

# logs index'ini kontrol et
Invoke-RestMethod -Uri "http://localhost:9200/logs/_count"

# Tüm logları getir (son 10)
Invoke-RestMethod -Uri "http://localhost:9200/logs/_search?size=10&sort=timestamp:desc"
```

## 🛠️ Proje Yapısı

```
/
├── docker-compose.yml          # Ana orchestration dosyası
├── fastapi-app/
│   ├── Dockerfile             # FastAPI container tanımı
│   ├── requirements.txt       # Python bağımlılıkları
│   ├── main.py               # FastAPI ana uygulama
│   ├── rabbitmq_producer.py  # RabbitMQ producer kodu
│   └── search_es.py          # Elasticsearch arama
├── flask-worker/
│   ├── Dockerfile             # Flask container tanımı
│   ├── requirements.txt       # Python bağımlılıkları
│   ├── worker.py             # Flask worker ana uygulama
│   └── rabbitmq_consumer.py  # RabbitMQ consumer kodu
└── README.md                  # Bu dosya
```

## 🔧 Geliştirme Notları

### Environment Variables

Docker Compose otomatik olarak şu değişkenleri ayarlar:

```yaml
RABBITMQ_HOST: rabbitmq
RABBITMQ_PORT: 5672
ELASTICSEARCH_HOST: elasticsearch
ELASTICSEARCH_PORT: 9200
```

### Retry Logic

- RabbitMQ ve Elasticsearch bağlantıları retry logic ile korunmuştur
- Servisler başlarken birbirlerini bekler (health checks)
- Hata durumunda otomatik yeniden deneme

### Message Persistence

- RabbitMQ mesajları durable (kalıcı) olarak saklanır
- Container restart durumunda mesajlar kaybolmaz

## 🎯 İleri Seviye Özellikler

### Kafka Entegrasyonu (Opsiyonel)

Kafka eklemek için `docker-compose.yml` dosyasına:

```yaml
  zookeeper:
    image: confluentinc/cp-zookeeper:latest
    environment:
      ZOOKEEPER_CLIENT_PORT: 2181

  kafka:
    image: confluentinc/cp-kafka:latest
    depends_on:
      - zookeeper
    ports:
      - "9092:9092"
    environment:
      KAFKA_ZOOKEEPER_CONNECT: zookeeper:2181
      KAFKA_ADVERTISED_LISTENERS: PLAINTEXT://kafka:9092
```

## 🐛 Sorun Giderme

### Elasticsearch başlamıyor
```powershell
# vm.max_map_count artırılmalı (Linux/WSL2)
wsl -d docker-desktop sysctl -w vm.max_map_count=262144
```

### RabbitMQ bağlantı hatası
```powershell
# Container'ın çalıştığını kontrol et
docker ps | Select-String rabbitmq

# Logları kontrol et
docker-compose logs rabbitmq
```

### Port zaten kullanımda
Başka bir uygulama portları kullanıyorsa `docker-compose.yml` dosyasında port numaralarını değiştirin.

## 📝 Test Senaryoları

### Senaryo 1: Basit Log Akışı
1. FastAPI'ye log gönder
2. RabbitMQ Management UI'da mesajı gör
3. Flask worker logunda işlendiğini gör
4. Elasticsearch'te ara ve bul

### Senaryo 2: Yoğun Yük Testi
```powershell
# 100 log gönder
1..100 | ForEach-Object {
    Invoke-RestMethod -Uri "http://localhost:8000/log" -Method POST -Headers @{"Content-Type"="application/json"} -Body "{`"message`":`"Test log $_`",`"level`":`"INFO`"}"
}
```

## 📚 Kaynaklar

- [FastAPI Dokümantasyonu](https://fastapi.tiangolo.com/)
- [RabbitMQ Tutorials](https://www.rabbitmq.com/getstarted.html)
- [Elasticsearch Guide](https://www.elastic.co/guide/en/elasticsearch/reference/current/index.html)
- [Flask Dokümantasyonu](https://flask.palletsprojects.com/)

## 👥 Katkıda Bulunanlar

Orhan Hoca'nın verdiği proje ödevi - Çarşamba derste kontrol edilecek.

---

**Not**: Kafka entegrasyonu ekleyenler daha çok sevilecek! 🚀
