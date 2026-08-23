"""Proje genelinde kullanılan tüm sabit değerler.

Sabitler koda gömülmek yerine burada toplanır; böylece chunk boyutu,
model adı gibi ayarlar tek bir yerden değiştirilebilir.
"""

from pathlib import Path

# Foundry Local üzerinde çalışan sohbet (cevap üretme) modelinin alias'ı.
CHAT_MODEL = "phi-4-mini"

# Foundry Local üzerinde çalışan embedding (vektörleştirme) modelinin alias'ı.
EMBEDDING_MODEL = "qwen3-embedding-0.6b"

# Uygulama adı; log ve arayüz mesajlarında kullanılır.
APP_NAME = "local-rag-assistant"

# Proje kök dizini: bu dosyanın (config.py) bulunduğu klasör.
# pathlib kullanıyoruz; böylece yol, çalışma dizininden bağımsız olarak
# her zaman proje köküne göre doğru çözülür.
PROJECT_ROOT = Path(__file__).parent

# Chunk'ların ve embedding vektörlerinin saklandığı SQLite veritabanı dosyası.
DB_PATH = PROJECT_ROOT / "rag.db"

# Bilgi tabanını oluşturan ham belgelerin bulunduğu klasör.
DOCUMENTS_DIR = PROJECT_ROOT / "documents"

# Bir chunk'ın hedef kelime sayısı.
# 200 seçildi çünkü: (1) tek bir konuyu/paragrafı kapsayacak kadar büyük,
# böylece embedding anlamlı bir bütünü temsil eder; (2) LLM'e TOP_K adet
# chunk verildiğinde bağlam penceresini şişirmeyecek kadar küçük.
# Çok küçük chunk'lar bağlamı parçalar, çok büyükler retrieval'ı bulanıklaştırır.
CHUNK_TARGET_WORDS = 200

# Bir sorgu için veritabanından getirilecek en benzer chunk sayısı.
# Küçük bilgi tabanında (5-10 belge) 3 chunk hem yeterli bağlam sağlar
# hem de alakasız metnin modele sızma riskini düşük tutar.
TOP_K = 3
