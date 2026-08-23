"""Retrieval katmanı: sorgu -> ilgili chunk'lar.

Kullanıcı sorgusunu embedding'e çevirir, SQLite'taki tüm chunk
vektörleriyle cosine similarity hesaplar (Python'da brute-force)
ve en benzer TOP_K chunk'ı döndürür.
"""

# TODO: sorgu metni için embedding üret (config.EMBEDDING_MODEL)
# TODO: SQLite'tan tüm chunk vektörlerini yükle (config.DB_PATH)
# TODO: cosine similarity hesapla (saf Python, brute-force)
# TODO: en benzer config.TOP_K chunk'ı (metin + kaynak belge adı) döndür
