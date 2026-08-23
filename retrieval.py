"""Sorguya en benzer chunk'ları bulur.

Veri seti küçük (5-10 belge) olduğu için tüm vektörler üzerinde
brute-force cosine similarity yeterli; ayrı bir vektör indeksi gerekmiyor.
"""

import numpy as np


def cosine_similarity(a: list[float], b: list[float]) -> float:
    """İki vektörün cosine similarity'sini döndürür (aralık: -1..1).

    Elle hesaplanıyor (nokta çarpımı / normların çarpımı) — müfredat
    hazır bir benzerlik fonksiyonu yerine bunu istiyor.
    """
    va = np.array(a, dtype=np.float64)
    vb = np.array(b, dtype=np.float64)
    return float(np.dot(va, vb) / (np.linalg.norm(va) * np.linalg.norm(vb)))
