"""Retrieval + LLM: sorguya, getirilen bağlama dayanan cevabı üretir."""

import config
import retrieval

# Sohbet modeli de embedding modeli gibi pahalı; bir kez yüklenir,
# süreç boyunca yeniden kullanılır.
_chat_model = None
_chat_client = None

# phi-4-mini küçük bir model ve bağlamı yok sayıp kendi bilgisini
# uydurmaya meyilli. Bu yüzden kurallar tek tek numaralandırılıyor,
# "bilmiyorum" cevabının tam kalıbı veriliyor ve dış bilgi yasağı
# birden fazla kez, açık ifadeyle tekrarlanıyor.
SYSTEM_PROMPT = """You are a question-answering assistant for a local document collection.
The user message contains CONTEXT passages from those documents, then a QUESTION.

Rules — follow all of them, without exception:
1. Answer using ONLY facts stated in the CONTEXT. Never use your own knowledge,
   even when you are certain of the answer.
2. If the CONTEXT does not contain the information needed to answer the
   QUESTION, reply with exactly this sentence and nothing else:
   "I don't have that information in my documents."
   Never guess. Never answer from memory. An unanswered question is a
   correct outcome, not a failure.
3. Keep answers short and direct: at most a few sentences.
4. End the answer with a new line in this format, naming only the source
   document(s) whose passages you actually used:
   Sources: <file name(s)>
   If rule 2 applies, omit the Sources line entirely."""


def _get_chat_client():
    """Sohbet istemcisini döndürür; modeli yalnızca ilk çağrıda yükler."""
    global _chat_model, _chat_client
    if _chat_client is None:
        _chat_model = retrieval.get_manager().catalog.get_model(config.CHAT_MODEL)
        # İlk kurulumda model diskte yoksa indirilir; zaten indirilmişse no-op.
        _chat_model.download(lambda p: print(f"\rDownloading model: {p:.0f}%", end="", flush=True))
        _chat_model.load()
        _chat_client = _chat_model.get_chat_client()
    return _chat_client


def unload_chat_model() -> None:
    """Yüklüyse sohbet modelini bellekten çıkarır; iş bitince çağrılır."""
    global _chat_model, _chat_client
    if _chat_model is not None:
        _chat_model.unload()
        _chat_model = None
        _chat_client = None


def _build_user_message(question: str, chunks: list[retrieval.RetrievedChunk]) -> str:
    """Bağlam ve soruyu, model karıştırmasın diye net etiketlerle ayırır."""
    context = "\n\n".join(f"[Source: {chunk.source}]\n{chunk.content}" for chunk in chunks)
    return f"CONTEXT:\n{context}\n\nQUESTION: {question}"


def answer_query(question: str) -> dict:
    """Soruya bağlam destekli cevap üretir.

    Dönüş: {"answer": str, "sources": list[str], "chunks_used": list}
    chunks_used skorlarıyla birlikte — hata ayıklama ve sunum için.
    """
    chunks = retrieval.get_top_chunks(question)

    response = _get_chat_client().complete_chat(
        [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": _build_user_message(question, chunks)},
        ]
    )
    answer = response.choices[0].message.content.strip()

    # Sıra korunarak tekilleştirilmiş kaynak adları (dict insertion order).
    sources = list(dict.fromkeys(chunk.source for chunk in chunks))
    return {
        "answer": answer,
        "sources": sources,
        "chunks_used": [
            {"source": chunk.source, "score": round(chunk.score, 4)} for chunk in chunks
        ],
    }
