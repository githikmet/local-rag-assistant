"""Proje genelinde kullanılan sabitler."""

from pathlib import Path

# Foundry Local model alias'ları.
CHAT_MODEL = "phi-4-mini"
EMBEDDING_MODEL = "qwen3-embedding-0.6b"

APP_NAME = "local-rag-assistant"

# Yollar bu dosyanın klasörüne göre çözülür; uygulama hangi dizinden
# çalıştırılırsa çalıştırılsın aynı dosyaları bulur.
PROJECT_ROOT = Path(__file__).parent
DB_PATH = PROJECT_ROOT / "rag.db"
DOCUMENTS_DIR = PROJECT_ROOT / "documents"

# 200 kelime: bir paragrafı bölmeyecek kadar büyük, TOP_K chunk bir arada
# LLM bağlamını şişirmeyecek kadar küçük.
CHUNK_TARGET_WORDS = 200

# 5-10 belgelik tabanda 3 chunk yeterli bağlam sağlıyor; daha fazlası
# alakasız metni prompt'a taşıyor.
TOP_K = 3
