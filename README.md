# Local RAG Assistant

Tamamen çevrimdışı çalışan RAG (Retrieval-Augmented Generation) soru-cevap
asistanı: Foundry Local üzerinde `phi-4-mini` + `qwen3-embedding-0.6b`,
vektör deposu olarak SQLite.

## 1. Proje Nedir?

Dil modelleri iki temel sınırla gelir: bilgileri eğitim verisinin kesim
tarihinde donmuştur ve özel/yerel belgelerinizi hiç görmemişlerdir. Daha
kötüsü, bilmedikleri bir şey sorulduğunda çoğu zaman "bilmiyorum" demek
yerine akıcı ama uydurma bir cevap üretirler (halüsinasyon). Bu proje, bu
problemi RAG yaklaşımıyla çözer: bilgi modele eğitimle gömülmez, soru
anında ilgili belge parçaları bulunup modele bağlam olarak verilir ve
model yalnızca bu bağlama dayanarak cevap üretir.

Sistem, `documents/` klasöründeki bilgi tabanını parçalara böler, her
parçayı embedding vektörüne çevirip SQLite'ta saklar. Soru geldiğinde
soruyu da aynı şekilde vektörleştirir, cosine similarity ile en benzer
parçaları bulur ve bunları sıkı kurallı bir sistem promptuyla dil
modeline iletir. Cevap, kullanılan kaynak belgelerin adlarıyla birlikte
gösterilir; cevabın bağlamda olmadığı durumda sistem uydurmak yerine
açıkça "bu bilgiye sahip değilim" der — projenin en kritik gereksinimi
budur.

Her şey tek makinede, internet bağlantısı olmadan çalışır (tek istisna:
kurulumda paket ve model indirme). Yerel çalışmanın gerekçesi hem
pratik hem ilkesel: belgeler ve sorular makineden hiç çıkmaz (gizlilik),
API ücreti yoktur ve sistem çevrimdışı ortamda da kullanılabilir.

## 2. Mimari

Dört katman, hepsi tek makinede:

| Katman   | Sorumluluk                           | Teknoloji     | Dosya          |
|----------|--------------------------------------|---------------|----------------|
| Arayüz   | Soruyu al, cevabı göster             | CLI           | `cli.py`       |
| Pipeline | Retrieval + generation orkestrasyonu | Python        | `rag.py`       |
| Veri     | Chunk metinleri + embedding'ler      | SQLite        | `ingest.py`, `retrieval.py` |
| AI       | Embedding ve cevap üretimi           | Foundry Local | `rag.py`, `retrieval.py`    |

Bir sorunun izlediği yol:

```mermaid
flowchart LR
    Q[Soru] --> E["Embedding<br>(qwen3-embedding-0.6b)"]
    E --> S["SQLite'taki tüm chunk<br>vektörleriyle cosine similarity"]
    S --> K["Top-3 chunk<br>(kaynak adı + skor)"]
    K --> P["Sistem promptu +<br>bağlam + soru"]
    P --> L["LLM<br>(phi-4-mini)"]
    L --> A["Cevap + kaynak<br>belge adları"]
```

Sabitler (`model alias'ları, chunk boyutu, top-k, yollar`) tek yerde:
`config.py`.

## 3. Kurulum (Windows / PowerShell)

Gereksinimler: Windows, Python 3.9+ (ben 3.13 kullandım), model indirme
için tek seferlik internet bağlantısı ve modeller için ~5.3 GB disk
alanı. Geliştirme ve testleri 15.6 GB RAM'li bir makinede yaptım.

**1. Foundry Local'ı kur:**

```powershell
winget install Microsoft.FoundryLocal
```

**2. Proje klasöründe sanal ortam oluştur ve aktive et:**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

> **Tuzak — "running scripts is disabled" hatası:** PowerShell script
> politikası aktivasyonu engelleyebilir. Çözüm (yalnızca bu oturum için,
> sistem politikasını değiştirmez):
> `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`

**3. Bağımlılıkları kur:**

```powershell
pip install -r requirements.txt
```

> **Tuzak — `ModuleNotFoundError`:** Neredeyse her zaman sanal ortamın
> aktif olmamasındandır. Paketi yeniden kurmadan önce komut isteminin
> başında `(.venv)` yazdığını doğrulayın.

**4. Bilgi tabanını içeri al:**

```powershell
python ingest.py
```

Modelleri ayrıca indirmek gerekmez; kod ilk çalıştırmada kendisi indirir.
`python ingest.py` ilk kez çalıştırıldığında embedding modeli iner
(`qwen3-embedding-0.6b-generic-cpu`, ~495 MB), `python cli.py` ilk kez
çalıştırıldığında sohbet modeli iner (`Phi-4-mini-instruct-generic-cpu`,
~4.8 GB — CPU varyantı). İnternet bağlantısı yalnızca bu iki adımda
gereklidir; sonrasında sistem tamamen çevrimdışı çalışır.

Veritabanı zaten doluysa `ingest.py` temizleyip yeniden doldurmadan önce
onay ister.

## 4. Kullanım

```powershell
python cli.py
```

Sorular İngilizce sorulur; `exit`, `quit` veya Ctrl+C ile çıkılır.
Örnek oturum (gerçek çıktı):

```
local-rag-assistant — ask a question about the local documents.
Type 'exit' or 'quit' to leave (Ctrl+C also works).

> How do I install Foundry Local?
Loading models — the first answer takes noticeably longer...

To install Foundry Local, you use the built-in package manager `winget`
on Windows with the following command:

winget install Microsoft.FoundryLocal

Sources: foundry-local-setup-and-models.md, foundry-local-overview.md

> What is the capital of France?

I don't have that information in my documents.

> exit
Models unloaded. Bye.
```

İlk çalıştırmada sohbet modeli indirilir (~4.8 GB, tek seferlik) ve ilk
soru model yüklemesini içerdiği için belirgin yavaştır; sonraki sorular
yüklü modeli yeniden kullanır. Bilgi tabanında olmayan bir soru
sorulduğunda sistem uydurmak yerine reddeder ve kaynak listelemez.

### Web arayüzü (Streamlit)

CLI'a ek olarak aynı pipeline'ı saran bir web arayüzü vardır; mevcut
modüllere dokunmaz, CLI çalışmaya devam eder:

```powershell
streamlit run app.py
```

Koyu temalı, kart tabanlı arayüz; tasarım kararlarını ekran kaydında
okunabilirlik yönlendirdi:

- **Skor çubukları:** "Retrieved context" panelinde her chunk'ın
  benzerlik skoru renkli yatay çubukla gösterilir (0.60 üstü yeşil,
  0.35–0.60 amber, altı sönük gri) — yüksek skor → cevap, düşük skor →
  dürüst red deseni bir bakışta görünür.
- **Örnek soru butonları:** demo sorularını tek tıkla girdi alanına
  doldurur.
- **Refusal ayrımı:** cevap kartı normal cevapta yeşil, red durumunda
  amber sol şerit ve "No answer in knowledge base" etiketi taşır; redde
  kaynak gösterilmez (CLI ile aynı mantık).
- **Yanıt süresi:** her cevabın altında gerçek üretim süresi yazar
  ("Generated in 27.4s").
- **Durum rozeti ve istatistikler:** başlıkta `phi-4-mini · local ·
  offline` rozeti; sayfa altında veritabanından canlı okunan belge /
  chunk / vektör boyutu satırı.

Modeller `st.cache_resource` ile bir kez yüklenir; kaynaklar
`answer_query()`'nin programatik `sources` alanından gelir.

## 5. Tasarım Kararları ve Gerekçeleri

**Neden SQLite (özel vektör veritabanı değil)?** SQLite'ı seçtim çünkü
bilgi tabanı 5-10 belge ve bu ölçekte tüm vektörleri okuyup tek tek
karşılaştırmak zaten anlık. Chroma/FAISS gibi araçlar büyük N'de hızlı
arama için var — burada ek bağımlılık getirip ölçülebilir bir kazanç
sağlamayacaklardı. SQLite ise Python standart kütüphanesiyle geliyor,
sunucusuz ve tüm depo tek dosya. Basit çözüm yetersiz kalmadan
özelleşmiş altyapıya geçmek istemedim.

**Neden `CHUNK_TARGET_WORDS = 200`?** 200'de karar kıldım: bir-iki
paragrafı bütün tutacak kadar büyük, top-3 ile birlikte bağlamı
yönetilebilir tutacak kadar küçük. Çok küçük chunk bağlamsız parçalar
üretiyor; çok büyüğü birden fazla konuyu karıştırıp embedding'i "bulanık
ortalamaya" çeviriyor ve LLM'in bağlam penceresini şişiriyor. Bölme
paragraf sınırlarında yapılır (cümle ortasından kesilmez) ve Markdown
başlıkları takip eden paragrafa yapıştırılır.

**Neden `TOP_K = 3`?** TOP_K'yı 3'te tuttum çünkü tek sonuca güvenmek
istemedim — ve bunun somut kanıtını testte gördüm: model yaşam döngüsü
sorusunda retrieval'ın
birinci sıradaki chunk'ı yanlış belgeden geldi, ama doğru belgenin
chunk'ları 2. ve 3. sırada bağlama girdiği için cevap yine doğru üretildi
(bkz. [TEST_RESULTS.md](TEST_RESULTS.md), Q2). Daha büyük k ise küçük
bilgi tabanında alakasız metni prompt'a taşımaya başlıyor.

**Neden refusal tespiti metin kontrolüyle (skor eşiğiyle değil)?**
Metin kontrolünü seçtim çünkü sistem promptu reddi sabit bir kalıba
bağlıyor; cevabın bu kalıpla başlayıp başlamadığına bakmak, modelin
*gerçekte* ne yaptığını ölçüyor.
Skor eşiği ise ne yapması *gerektiğinin* tahmini olurdu: eşiğin altında
model yine de cevap verirse ya da üstünde reddederse, ekrandaki kaynak
gösterimi cevapla çelişirdi.

**Neden kaynaklar programatik gösteriliyor (modelin metninden değil)?**
Test sırasında model kendi "Sources:" satırını dört farklı biçimde yazdı
(`[x]`, `[Source: x]`, `<x>`, düz metin). Küçük modelde biçim talimatına
tam uyum güvenilir değil. Retrieval'ın hangi belgeleri getirdiği ise
kesin bilgi; bu yüzden kaynakları modelin metninden değil,
`answer_query()`'nin programatik `sources` alanından gösteriyorum.

**Neden `phi-4-mini`?** Projenin en kritik gereksinimi — "bağlamda yoksa
bilmiyorum de" — bir talimat takibi meselesi ve phi-4-mini bu boyutta
talimat takibinde güvenilir çıktı: testte dört refusal senaryosunun
dördü de birebir istenen kalıpla döndü. Alternatif olarak `qwen3-1.7b`'yi
denedim: cevaplarında düşünme modu etiketleri üretti ve RAG'i yanlış
tanımladı; doğruluk kriterini geçemediği için eledim.

## 6. Bilinen Limitasyonlar

- **Çıkarım Windows'ta CPU'da çalışır.** `foundry-local-sdk` paketi
  platforma göre farklı binary kurar: Linux x86_64'te CUDA destekli
  (`onnxruntime-gpu` + `onnxruntime-genai-cuda`), Windows ve macOS'ta
  CPU-only (`onnxruntime-core` + `onnxruntime-genai-core`). Bu yüzden
  SDK kataloğu GPU varyantı sunmaz ve makinede CUDA GPU olsa bile
  kullanılmaz; yanıt süresi soru başına ~25–30 saniyedir. Olası çözüm
  `foundry-local-sdk-winml` varyantı (Windows ML ile donanım hızlandırma)
  — zaman kısıtı nedeniyle test edilmedi. Ayrıntılı inceleme:
  [TEST_RESULTS.md](TEST_RESULTS.md) §5.
- **Sentez gerektiren sorularda zayıflık.** Bağlamı süzmeyi veya tersine
  çevirmeyi gerektiren sorularda küçük model hata yapabiliyor: testte
  "on-device çalışmanın dezavantajları" sorusunda model, bağlamda avantaj
  olarak anlatılan maddeleri dezavantaj diye listeledi
  ([TEST_RESULTS.md](TEST_RESULTS.md), Q8). Retrieval doğru chunk'ı
  getirmişti; sınır üretim tarafında.
- **Bilgi tabanı küçük.** 7 belge / 22 chunk. Sistem bu kapsamın
  dışındaki her soruya (tasarım gereği) "bilmiyorum" der.
- **Sistem İngilizce çalışır.** Bilgi tabanı, sistem promptu ve sorular
  İngilizce. Bu bilinçli bir karar: `phi-4-mini` Türkçede zayıf ve
  refusal garantisi hassas talimat takibi gerektiriyor; Türkçe'de bu
  güvence verilemedi.
- **CLI ve SDK ayrı dünyalar.** Foundry Local CLI ile Python SDK ayrı
  model önbellekleri ve ayrı execution provider kurulumları kullanır;
  `foundry model list` çıktısı SDK'nın gerçekte kullandığı varyantı
  yansıtmaz (örn. CLI GPU varyantı gösterirken SDK CPU varyantını
  çalıştırır). Bu ayrım, performans teşhisini zorlaştıran etkenlerden
  biriydi.
- **Ölçek.** Benzerlik araması brute-force: her soruda 1024 boyutlu
  sorgu vektörü tüm chunk vektörleriyle tek tek karşılaştırılır. 22
  chunk'ta bu anlıktır; on binlerce chunk'a çıkıldığında yaklaşık arama
  indeksli gerçek bir vektör veritabanı gerekir.

## 7. Kaynaklar

- [Foundry Local dokümantasyonu (Microsoft Learn)](https://learn.microsoft.com/azure/ai-foundry/foundry-local/) —
  kurulum, CLI, model kataloğu
- [foundry-local-sdk (PyPI)](https://pypi.org/project/foundry-local-sdk/) — Python SDK paketi
- [Python `sqlite3` modülü](https://docs.python.org/3/library/sqlite3.html) — gömülü veritabanı erişimi
- [NumPy dokümantasyonu](https://numpy.org/doc/) — vektör işlemleri (dot, norm)
- [SQLite dokümantasyonu](https://www.sqlite.org/docs.html)

Test sonuçları ve performans incelemesi: [TEST_RESULTS.md](TEST_RESULTS.md)
