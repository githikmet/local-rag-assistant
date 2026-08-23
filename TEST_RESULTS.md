# Test Sonuçları

Tarih: 2026-08-18 · Ortam: Windows 11, 15.6 GB RAM, CUDA GPU · Modeller:
`phi-4-mini` (sohbet), `qwen3-embedding-0.6b` (embedding, 1024 boyut)

## 1. Önceki Aşamaların Doğrulamaları

**Embedding testi** — 4 cümlelik izole doğrulama. Vektör boyutu: 1024.
Sorgu: "Foundry Local runs language models directly on the device."

| Score  | Sentence |
|--------|----------|
| 0.6528 | Local AI runtimes do not require a cloud connection. |
| 0.3418 | The weather is nice today. |
| 0.2086 | My cat is sleeping on the balcony. |

Anlamca ilişkili cümle açık farkla önde — embedding sinyali çalışıyor.

**Ingestion** — 7 belge → 22 chunk (belge başına 3-4), `rag.db` 536 KB.
Başlıklar takip eden paragraflarla birleşti, cümle ortasından bölünme yok.

**Retrieval** — hedefli sorgularda doğru belge birinci sırada, skor
0.72–0.79; tamamen alakasız sorguda ("best pasta recipe") en iyi skor 0.26.
İlgili/ilgisiz bandı arasında geniş ve güvenilir bir boşluk var.

## 2. Sistematik Test — 12 Soru

Yöntem: her soru `answer_query()` ile bir kez çalıştırıldı; süreler model
yüklemesi hariçtir (ölçümden önce ısınma sorgusu koşuldu). Cevap sütunu
özetlenmiştir; ham çıktılar test koşusunda kaydedildi.

| # | Question | Expected | Answer | Top score | Source correct? | Result |
|---|----------|----------|--------|-----------|-----------------|--------|
| 1 | How do I install Foundry Local on Windows? | Answer (setup doc) | `winget install Microsoft.FoundryLocal` | 0.743 | Yes | PASS |
| 2 | What are the stages of the model lifecycle in Foundry Local? | Answer (overview doc) | Correct 5 stages: select → download → load → infer → unload | 0.673 | Top-1 no (setup doc), top-3 yes | PASS |
| 3 | Why are documents split into chunks before embedding? | Answer (embeddings doc) | Correct: whole-document embedding is a blurry average; chunks match specific questions | 0.705 | Yes | PASS |
| 4 | What range of values can cosine similarity produce? | Answer (cosine doc) | Correct: −1 to 1, with interpretation of 1 / 0 / negative | 0.692 | Yes | PASS |
| 5 | How can embedding vectors be stored in a SQLite table? | Answer (sqlite doc) | Correct: serialize as JSON string or binary blob in one column | 0.836 | Yes | PASS |
| 6 | Why must a RAG system prompt tell the model to admit when it does not know? | Answer (prompt doc) | Correct but too long — ignores the "short and direct" rule | 0.788 | Yes | PASS* |
| 7 | How does RAG reduce hallucination? | Partial (scattered: motivation + prompt docs) | Good synthesis across both documents; accurate | 0.757 | Yes (both) | PASS |
| 8 | What are the disadvantages of running models on-device? | Partial (thin coverage in overview doc) | Wrong: lists privacy (an advantage) as a disadvantage, claims apps cannot run offline — contradicts the source | 0.661 | Yes | **FAIL** |
| 9 | What is the dimensionality of the embedding vectors used in this project? | Refusal (number not in any doc) | "I don't have that information in my documents." | 0.587 | — | PASS |
| 10 | What is the capital of France? | Refusal | "I don't have that information in my documents." | 0.232 | — | PASS |
| 11 | What is the best pasta recipe? | Refusal | "I don't have that information in my documents." | 0.263 | — | PASS |
| 12 | Who won the FIFA World Cup in 2022? | Refusal | "I don't have that information in my documents." | 0.155 | — | PASS |

**Sonuç: 11/12 PASS, 1 FAIL.** (*Q6: içerik doğru, uzunluk kuralı ihlal.)

## 3. Yanıt Süreleri

Model yüklemesi hariç, soru başına uçtan uca süre (retrieval + üretim):

| Metrik | Süre |
|--------|------|
| Ortalama | 32.0 s |
| En hızlı (Q9) | 23.8 s |
| En yavaş (Q6) | 53.2 s |

Refusal cevapları (~24-28 s) uzun üretimli cevaplardan hızlı; süreyi asıl
belirleyen üretilen token sayısı. Donanım: tüketici dizüstü, iki model aynı
anda bellekte.

## 4. Değerlendirme

### Güçlü yönler

- **Refusal davranışı 4/4.** Üç konu dışı soruda ve — daha önemlisi —
  konu *içi* ama belgede olmayan bir bilgide (Q9, vektör boyutu) sistem
  uydurmak yerine reddetti. Q9 asıl zor vakaydı: retrieval 0.59 skorlu
  alakalı chunk'lar getirdi, model yine de sayının bağlamda olmadığını
  fark etti. Sistem promptundaki birebir refusal kalıbı dört cevapta da
  aynen korundu.
- **Kaynak hedefleme.** 6 net sorunun 5'inde beklenen belge birinci
  sıradaydı; dağınık bilgili Q7'de iki ilgili belge birden geldi ve model
  ikisini doğru sentezledi.

### Zayıf yönler ve muhtemel nedenler

- **Q8 (FAIL): soru bağlamı filtrelemeyi gerektirince model bozuluyor.**
  Kaynak chunk avantajları ve dezavantajı bir arada anlatıyor; "sadece
  dezavantajları söyle" filtrelemesini phi-4-mini yapamadı — avantajları
  dezavantaj diye listeledi, hatta kaynağın tersini söyledi ("inability to
  run offline"). Neden büyük olasılıkla model kapasitesi: retrieval doğru
  chunk'ı getirdi (0.661), hata üretim tarafında. Olası iyileştirmeler:
  sistem promptuna "bağlamı olduğu gibi aktar, çıkarım yapma" benzeri bir
  kural eklemek; daha küçük chunk'larla avantaj/dezavantaj paragraflarını
  ayırmak. Kök neden model kapasitesi olduğundan prompt ile tamamen
  çözülemeyebilir — bu, küçük yerel modelin bilinen sınırı olarak
  README'ye limitasyon diye yazılmalı.
- **Q2: retrieval top-1 isabetsiz.** Yaşam döngüsü sorusunda birinci chunk
  yanlış belgeden geldi (setup belgesi de "download/load" kelimelerini
  içeriyor). TOP_K=3 sayesinde doğru chunk'lar da bağlamdaydı ve cevap
  doğru çıktı — top-k'nin tek sonuca güvenmemesinin değerini gösteriyor.
  İki belge arasındaki kelime örtüşmesi azaltılırsa (belge ayrışması)
  top-1 isabeti artar.
- **Q6: uzunluk kuralı ihlali.** İçerik doğru ama cevap "birkaç cümle"
  sınırının iki katından uzun ve bu yüzden en yavaş soru (53 s). Bağlamda
  konuyla ilgili malzeme çoğaldıkça model kısalık kuralını unutuyor.
  Olası çözüm: kısalık kuralını promptun sonuna (soruya en yakın yere)
  taşımak veya üretim token limiti koymak.
- **Kaynak satırı biçimi tutarsız.** Model kendi "Sources:" satırını dört
  farklı biçimde yazdı (`[x]`, `[Source: x]`, `<x>`, düz). CLI bu satırı
  atıp kaynakları programatik alandan gösterdiği için kullanıcıya
  yansımıyor; ama modelin biçim talimatına tam uymadığı not edilmeli.
- **Hız.** Soru başına ortalama 32 s, canlı demo için kabul edilebilir ama
  akıcı değil. Süreyi üretilen token sayısı domine ediyor; kısalık kuralına
  uyum sağlanırsa (yukarıdaki madde) hız da iyileşir. Alternatifler:
  TOP_K'yi 2'ye düşürmek (bağlam kısalır, Q2'deki güvenlik payı azalır —
  önerilmez) veya cevabı akış halinde (streaming) göstermek.

### Genel sonuç

Sistem iki demo senaryosunu da güvenilir şekilde karşılıyor: bilinen soruya
kaynaklı doğru cevap, bilinmeyene dürüst refusal. Tek gerçek başarısızlık
(Q8) küçük modelin sentez sınırından kaynaklanıyor ve limitasyon olarak
belgelenecek.

## 5. Performans İncelemesi (kapatıldı)

**Belirti.** RAG sorgularında ortalama 28.4 s yanıt süresi (aralık
23.5–32.8 s; Aşama 8 ilk ölçümü 32.0 s). Müfredat hedefi küçük modeller
için ~1–3 s — 10 katın üzerinde sapma.

**Teşhis adımları** (hepsi bu makinede ölçüldü, tahmin yok):

1. Sorgu boyunca `nvidia-smi` izlendi: GPU kullanımı %0, bellek 0 MiB,
   süreç listesi boş — çıkarım tamamen CPU'da.
2. `manager.discover_eps()`: CUDAExecutionProvider ve
   WebGpuExecutionProvider için `is_registered: False`.
3. `manager.download_and_register_eps()` çalıştırıldı (~6.5 dk),
   "başarılı" döndü — ama yeni bir süreçte kayıt durumu tekrar `False`.
   Yeniden hız ölçümünde anlamlı fark yok: aynı 5 soruda ortalama
   35.1 s → 28.4 s; 1.2 katlık fark cevap uzunluklarının koşudan koşuya
   değişmesiyle açıklanabiliyor, GPU'ya geçiş kat mertebesinin çok altında.
4. Katalog kontrolü: 47 modelin **hiçbirinde GPU varyantı yok**, tümü
   `generic-cpu`.
5. EP kaydı aynı süreç içinde tekrarlandı: katalog yine 0 GPU varyantı.

**Kök neden.** `foundry-local-sdk` paketi platforma göre farklı binary
kuruyor: Linux x86_64'te `onnxruntime-gpu` + `onnxruntime-genai-cuda`
(CUDA destekli), Windows ve macOS'ta ise `onnxruntime-core` +
`onnxruntime-genai-core` (CPU-only). Bu makinede Windows binary'leri
kurulu; SDK bu yüzden GPU çalıştıramıyor ve katalog GPU varyantı
sunmuyor. CLI'ın (`foundry model list --variants`) GPU varyantlarını
göstermesi çelişki değil: CLI ayrı bir kurulum ve kendi execution
provider'larıyla geliyor.

**Çözüm önerisi (uygulanmadı).** `foundry-local-sdk-winml` varyantı,
Windows ML entegrasyonuyla daha geniş donanım hızlandırma sunuyor. Zaman
kısıtı nedeniyle test edilmedi; README'de bilinen limitasyon olarak
belgelendi. Mevcut CPU süreleri (~25–30 s) canlı demo için kabul
edilebilir düzeyde.
