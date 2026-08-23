"""RAG hattı: retrieval + LLM = cevap.

Sorgu için ilgili chunk'ları retrieval katmanından alır, bunları
bağlam olarak sohbet modeline verir ve modelin yalnızca bu bağlama
dayanan cevabını (kaynak belge adlarıyla birlikte) döndürür.
"""

# TODO: retrieval.py ile ilgili chunk'ları getir
# TODO: sistem promptu yaz — bağlam dışı soruda "Bu bilgiye sahip değilim"
#       tarzı dürüst cevap garanti edilmeli (uydurma YOK)
# TODO: chunk'ları bağlam olarak prompt'a yerleştir
# TODO: Foundry Local üzerinden config.CHAT_MODEL ile cevap üret
# TODO: cevabı kaynak belge adlarıyla birlikte döndür
