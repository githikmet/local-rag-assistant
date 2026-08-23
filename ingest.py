"""Belge alma hattı: belge -> chunk -> embedding -> SQLite."""

import json
import re
import sqlite3

from foundry_local_sdk import Configuration, FoundryLocalManager

import config


def read_documents() -> list[tuple[str, str]]:
    """documents/ altındaki .md ve .txt dosyalarını (dosya adı, içerik) olarak okur."""
    return [
        (path.name, path.read_text(encoding="utf-8"))
        for path in sorted(config.DOCUMENTS_DIR.glob("*"))
        if path.suffix.lower() in {".md", ".txt"}
    ]


def chunk_text(text: str, target_words: int = config.CHUNK_TARGET_WORDS) -> list[str]:
    """Metni paragraf sınırlarından bölerek hedef kelime sayısında parçalar üretir."""
    # Boş satırla ayrılmış bloklar halinde böl; paragraf bütünlüğü korunduğu
    # için cümle ortasından kesilme hiç yaşanmaz.
    blocks = [b.strip() for b in re.split(r"\n\s*\n", text) if b.strip()]

    # Salt başlık blokları takip eden paragrafa yapıştırılır; yoksa başlık
    # tek başına anlamsız bir chunk olur, paragraf da bağlamsız kalır.
    paragraphs: list[str] = []
    pending_heading = ""
    for block in blocks:
        if all(line.lstrip().startswith("#") for line in block.splitlines()):
            pending_heading = f"{pending_heading}\n\n{block}".strip()
            continue
        paragraphs.append(f"{pending_heading}\n\n{block}".strip() if pending_heading else block)
        pending_heading = ""
    if pending_heading:
        paragraphs.append(pending_heading)

    chunks: list[str] = []
    current: list[str] = []
    word_count = 0
    for para in paragraphs:
        words = len(para.split())
        # Hedef aşılacaksa mevcut chunk'ı kapat. Tek başına hedefi aşan bir
        # paragraf bölünmez, kendi chunk'ı olur — bütünlük boyuttan önemli.
        if current and word_count + words > target_words:
            chunks.append("\n\n".join(current))
            current, word_count = [], 0
        current.append(para)
        word_count += words
    if current:
        chunks.append("\n\n".join(current))
    return chunks


def prepare_database(db: sqlite3.Connection) -> bool:
    """Tabloyu oluşturur; doluysa kullanıcı onayıyla temizler.

    Devam edilebilecekse True döndürür.
    """
    db.execute(
        """
        CREATE TABLE IF NOT EXISTS chunks (
            id INTEGER PRIMARY KEY,
            source TEXT NOT NULL,
            content TEXT NOT NULL,
            embedding TEXT NOT NULL
        )
        """
    )
    count = db.execute("SELECT COUNT(*) FROM chunks").fetchone()[0]
    if count:
        answer = input(f"Database already holds {count} chunks. Clear and re-ingest? [y/N] ")
        if answer.strip().lower() != "y":
            return False
        db.execute("DELETE FROM chunks")
        db.commit()
    return True


def embed_chunks(texts: list[str]) -> list[list[float]]:
    """Chunk metinlerini Foundry Local ile embedding vektörlerine çevirir."""
    FoundryLocalManager.initialize(Configuration(app_name=config.APP_NAME))
    manager = FoundryLocalManager.instance
    model = manager.catalog.get_model(config.EMBEDDING_MODEL)
    model.download(lambda p: print(f"\rDownloading model: {p:.0f}%", end="", flush=True))
    print(f"Loading {config.EMBEDDING_MODEL}...")
    model.load()
    try:
        client = model.get_embedding_client()
        # Toplu API tek tek çağrılardan belirgin şekilde hızlı.
        batch = client.generate_embeddings(texts)
        return [item.embedding for item in batch.data]
    finally:
        model.unload()


def main() -> None:
    docs = read_documents()
    if not docs:
        print(f"No documents found in {config.DOCUMENTS_DIR}. Add .md or .txt files first.")
        return

    all_chunks = [(name, chunk) for name, text in docs for chunk in chunk_text(text)]

    db = sqlite3.connect(config.DB_PATH)
    try:
        if not prepare_database(db):
            print("Aborted; database left untouched.")
            return

        vectors = embed_chunks([content for _, content in all_chunks])

        db.executemany(
            "INSERT INTO chunks (source, content, embedding) VALUES (?, ?, ?)",
            [
                (source, content, json.dumps(vector))
                for (source, content), vector in zip(all_chunks, vectors)
            ],
        )
        db.commit()
        print(f"Ingested {len(docs)} documents as {len(all_chunks)} chunks into {config.DB_PATH.name}.")
    finally:
        db.close()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:  # kullanıcıya stack trace yerine anlaşılır mesaj
        print(f"Ingestion failed: {exc}")
        raise SystemExit(1)
