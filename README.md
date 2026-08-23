# Local RAG Assistant

Tamamen çevrimdışı çalışan RAG (Retrieval-Augmented Generation) soru-cevap
asistanı: Foundry Local üzerinde `phi-4-mini` + `qwen3-embedding-0.6b`,
vektör deposu olarak SQLite.

> Bu README taslaktır; amaç, kurulum, kullanım ve tasarım kararları
> bölümleri eklenecek.

## Bilinen Limitasyonlar

- **Çıkarım Windows'ta CPU'da çalışır.** `foundry-local-sdk` paketi
  platforma göre farklı binary kurar: Linux x86_64'te CUDA destekli
  (`onnxruntime-gpu` + `onnxruntime-genai-cuda`), Windows ve macOS'ta
  CPU-only (`onnxruntime-core` + `onnxruntime-genai-core`). Bu yüzden
  SDK kataloğu GPU varyantı sunmaz ve makinede CUDA GPU olsa bile
  kullanılmaz; yanıt süresi soru başına ~25–30 saniyedir. Olası çözüm
  `foundry-local-sdk-winml` varyantı (Windows ML ile donanım hızlandırma)
  — zaman kısıtı nedeniyle test edilmedi. Ayrıntılı inceleme:
  [TEST_RESULTS.md](TEST_RESULTS.md) §5.
