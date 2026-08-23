"""Belge alma (ingestion) hattı: belge -> chunk -> embedding -> SQLite.

documents/ klasöründeki metin belgelerini okur, CHUNK_TARGET_WORDS
hedefine göre parçalara böler, her parça için Foundry Local üzerinden
embedding vektörü üretir ve sonuçları SQLite veritabanına yazar.
"""

# TODO: documents/ klasöründeki belgeleri oku
# TODO: metni chunk'lara böl (config.CHUNK_TARGET_WORDS)
# TODO: her chunk için embedding üret (config.EMBEDDING_MODEL, Foundry Local)
# TODO: chunk + embedding + kaynak belge adını SQLite'a kaydet (config.DB_PATH)
