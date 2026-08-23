"""Sorguya en benzer chunk'ları bulur.

Veri seti küçük (5-10 belge) olduğu için tüm vektörler üzerinde
brute-force cosine similarity yeterli; ayrı bir vektör indeksi gerekmiyor.
"""

import json
import sqlite3
from dataclasses import dataclass

import numpy as np
from foundry_local_sdk import Configuration, FoundryLocalManager

import config

# Model yükleme pahalı (saniyeler + GB'larca RAM). Bu yüzden modül
# seviyesinde bir kez yüklenir ve süreç boyunca yeniden kullanılır;
# rag.py / cli.py her soruda yeniden yükleme maliyeti ödemez.
_manager_initialized = False
_embedding_model = None
_embedding_client = None


@dataclass
class RetrievedChunk:
    """Retrieval sonucu: chunk metni, kaynak dosya adı ve benzerlik skoru."""

    content: str
    source: str
    score: float


def get_manager() -> FoundryLocalManager:
    """Foundry Local yöneticisini döndürür; ilk çağrıda bir kez başlatır.

    Aynı süreçte ikinci kez initialize çağırmamak için bayrakla izleniyor;
    rag.py de sohbet modeli için bu fonksiyonu kullanabilir.
    """
    global _manager_initialized
    if not _manager_initialized:
        FoundryLocalManager.initialize(Configuration(app_name=config.APP_NAME))
        _manager_initialized = True
    return FoundryLocalManager.instance


def _get_embedding_client():
    """Embedding istemcisini döndürür; modeli yalnızca ilk çağrıda yükler."""
    global _embedding_model, _embedding_client
    if _embedding_client is None:
        _embedding_model = get_manager().catalog.get_model(config.EMBEDDING_MODEL)
        _embedding_model.load()
        _embedding_client = _embedding_model.get_embedding_client()
    return _embedding_client


def unload_embedding_model() -> None:
    """Yüklüyse embedding modelini bellekten çıkarır; iş bitince çağrılır."""
    global _embedding_model, _embedding_client
    if _embedding_model is not None:
        _embedding_model.unload()
        _embedding_model = None
        _embedding_client = None


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """İki vektörün cosine similarity'sini döndürür (aralık: -1..1).

    Elle hesaplanıyor (nokta çarpımı / normların çarpımı) — müfredat
    hazır bir benzerlik fonksiyonu yerine bunu istiyor.
    """
    va = np.array(a, dtype=np.float64)
    vb = np.array(b, dtype=np.float64)
    return float(np.dot(va, vb) / (np.linalg.norm(va) * np.linalg.norm(vb)))


def _load_chunks() -> list[tuple[str, str, list[float]]]:
    """SQLite'taki tüm chunk'ları (kaynak, içerik, vektör) olarak yükler."""
    if not config.DB_PATH.exists():
        raise RuntimeError("Database not found. Run ingest.py first.")
    db = sqlite3.connect(config.DB_PATH)
    try:
        rows = db.execute("SELECT source, content, embedding FROM chunks").fetchall()
    finally:
        db.close()
    if not rows:
        raise RuntimeError("Database is empty. Run ingest.py first.")
    return [(source, content, json.loads(embedding)) for source, content, embedding in rows]


def get_top_chunks(query: str, k: int = config.TOP_K) -> list[RetrievedChunk]:
    """Sorguya en benzer k chunk'ı skorlarıyla, en benzerden başlayarak döndürür.

    Skor dışarı veriliyor: hata ayıklamada ve sunumda retrieval'ın
    gerçekten çalıştığını göstermenin tek yolu bu.
    """
    client = _get_embedding_client()
    query_vector = client.generate_embedding(query).data[0].embedding

    scored = [
        RetrievedChunk(content, source, cosine_similarity(query_vector, vector))
        for source, content, vector in _load_chunks()
    ]
    scored.sort(key=lambda chunk: chunk.score, reverse=True)
    return scored[:k]
