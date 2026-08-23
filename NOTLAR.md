Aşama 3 — Embedding doğrulaması

Model: qwen3-embedding-0.6b, vektör boyutu 1024

Sorgu: "Foundry Local runs language models directly on the device."

Skor	Cümle
0.6528	Local AI runtimes do not require a cloud connection.
0.3418	The weather is nice today.
0.2086	My cat is sleeping on the balcony.

Aşama 4 — Ingestion

7 belge → 22 chunk (belge başına 3-4), rag.db 536 KB

Aşama 5 — Retrieval
Sorgu	En yüksek skor	Kaynak
How do I install Foundry Local?	0.7249	foundry-local-setup-and-models.md
What is cosine similarity?	0.7900	vector-similarity-cosine.md
Why not use a vector database?	0.7622	sqlite-as-vector-store.md
What is the best pasta recipe?	0.2631	(alakasız, hepsi düşük)