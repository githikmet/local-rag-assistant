"""Streamlit web arayüzü: cli.py ile aynı pipeline'ın görsel sarmalayıcısı.

rag.py / retrieval.py / cli.py'a dokunmaz; CLI çalışmaya devam eder.
Tasarım 2 dakikalık ekran kaydı için: koyu tema, büyük font, skor çubukları.
"""

import html
import json
import sqlite3
import time

import streamlit as st

import config
import rag
import retrieval

# cli.py ile aynı refusal tespiti: sistem promptunun sabit kalıbı,
# modelin gerçekte reddedip reddetmediğini metinden söyler.
REFUSAL_PREFIX = "i don't have that information"

# PRESENTATION.md'deki demo sorularıyla birebir aynı.
SAMPLE_QUESTIONS = [
    ("Install Foundry Local", "How do I install Foundry Local on Windows?"),
    ("Capital of France", "What is the capital of France?"),
    ("Embedding dimensions", "What is the dimensionality of the embedding vectors used in this project?"),
]

ACCENT = "#22d3ee"   # tek vurgu rengi (camgöbeği)
OK = "#2dd4a7"       # cevap şeridi + yüksek skor
WARN = "#f5b04a"     # refusal şeridi + orta skor
DIM = "#4a5563"      # düşük skor
MUTED = "#8b98a9"    # ikincil metin (orta gri, zeminle yeterli kontrast)

st.set_page_config(page_title="Local RAG Assistant", layout="centered")

# Az ve hedefli CSS: video sıkıştırmasında okunabilirlik için büyük taban
# font, belirgin çubuklar, kart köşe/gölge. Blur/gradyan/animasyon yok.
st.markdown(
    f"""
    <style>
    .block-container {{ max-width: 820px; padding-top: 2rem; }}
    html {{ font-size: 17px; }}
    .stMarkdown p, .stMarkdown li {{ font-size: 1.1rem; line-height: 1.65; }}
    div[data-testid="stVerticalBlockBorderWrapper"] {{
        background: #151c25;
        border: 1px solid #232c38;
        border-radius: 14px;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.25);
    }}
    div[class*="st-key-card_ok"] div[data-testid="stVerticalBlockBorderWrapper"],
    div[class*="st-key-card_ok"][data-testid="stVerticalBlockBorderWrapper"] {{
        border-left: 4px solid {OK} !important;
    }}
    div[class*="st-key-card_refused"] div[data-testid="stVerticalBlockBorderWrapper"],
    div[class*="st-key-card_refused"][data-testid="stVerticalBlockBorderWrapper"] {{
        border-left: 4px solid {WARN} !important;
    }}
    .mono {{ font-family: ui-monospace, Consolas, monospace; }}
    .meta {{ font-family: ui-monospace, Consolas, monospace; color: {MUTED}; font-size: 0.88rem; }}
    .tag {{
        font-family: ui-monospace, Consolas, monospace;
        font-size: 0.82rem; padding: 2px 10px; border-radius: 6px;
        display: inline-block; margin-bottom: 6px;
    }}
    .tag-ok {{ color: {OK}; border: 1px solid {OK}55; background: {OK}14; }}
    .tag-refused {{ color: {WARN}; border: 1px solid {WARN}55; background: {WARN}14; }}
    .src-badge {{
        font-family: ui-monospace, Consolas, monospace;
        font-size: 0.9rem; color: #cbd5e1;
        border: 1px solid #2b3644; border-radius: 6px;
        background: #1a222d; padding: 3px 10px;
        display: inline-block; margin: 0 8px 6px 0;
    }}
    .bar-track {{ background: #232c38; border-radius: 6px; height: 14px; flex: 1; }}
    .bar-fill {{ height: 14px; border-radius: 6px; }}
    .chunk-snippet {{
        color: {MUTED}; font-size: 0.95rem; margin-top: 4px;
        display: -webkit-box; -webkit-line-clamp: 2;
        -webkit-box-orient: vertical; overflow: hidden;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_resource(show_spinner="Loading models — first run takes a while...")
def load_models() -> bool:
    """Her iki modeli belleğe alır; cache_resource sayesinde süreçte bir kez.

    rag/retrieval modüllerine dokunmama kısıtı yüzünden modül-içi lazy
    yükleyiciler doğrudan çağrılıyor.
    """
    retrieval._get_embedding_client()
    rag._get_chat_client()
    return True


@st.cache_data
def kb_stats() -> tuple[int, int, int] | None:
    """Bilgi tabanı istatistiklerini veritabanından canlı okur."""
    if not config.DB_PATH.exists():
        return None
    db = sqlite3.connect(config.DB_PATH)
    try:
        docs, chunks = db.execute("SELECT COUNT(DISTINCT source), COUNT(*) FROM chunks").fetchone()
        row = db.execute("SELECT embedding FROM chunks LIMIT 1").fetchone()
    finally:
        db.close()
    if not chunks or row is None:
        return None
    return docs, chunks, len(json.loads(row[0]))


def answer_body(result: dict) -> str:
    """Modelin tutarsız biçimli 'Sources:' satırını cevaptan düşürür."""
    return "\n".join(
        line
        for line in result["answer"].splitlines()
        if not line.lstrip().lower().startswith("sources:")
    ).strip()


def fill_question(text: str) -> None:
    """Örnek soru butonu: tam soruyu girdi alanına doldurur."""
    st.session_state["question_input"] = text


def score_color(score: float) -> str:
    """Skor çubuğu rengi: eşik tabanlı (yüksek/orta/düşük)."""
    if score >= 0.60:
        return OK
    if score >= 0.35:
        return WARN
    return DIM


# --- Başlık + durum rozeti ---
title_col, badge_col = st.columns([3, 1], vertical_alignment="bottom")
with title_col:
    st.title("Local RAG Assistant")
with badge_col:
    st.markdown(
        f'<div class="meta" style="text-align:right">{config.CHAT_MODEL} · local · offline</div>',
        unsafe_allow_html=True,
    )

# --- Soru kartı ---
with st.container(border=True):
    with st.form("ask_form", border=False):
        st.text_input(
            "Your question",
            key="question_input",
            placeholder="Ask about the local knowledge base...",
        )
        submitted = st.form_submit_button("Ask", type="primary")
    cols = st.columns(len(SAMPLE_QUESTIONS))
    for col, (label, full_question) in zip(cols, SAMPLE_QUESTIONS):
        col.button(label, key=f"sample_{label}", on_click=fill_question,
                   args=(full_question,), use_container_width=True)

question = st.session_state.get("question_input", "").strip()
if submitted and question:
    load_models()
    try:
        # İki aşamalı bekleme: retrieval ayrı çağrılıyor ki hem spinner
        # gerçek işi yansıtsın hem de bağlam paneli chunk metinlerine sahip
        # olsun (answer_query'nin chunks_used alanı metin içermiyor).
        # answer_query retrieval'ı içinde tekrarlar; sorgu embedding'i
        # üretim süresinin yanında ihmal edilebilir.
        start = time.perf_counter()
        with st.spinner("Searching documents..."):
            chunks = retrieval.get_top_chunks(question)
        with st.spinner("Generating answer..."):
            result = rag.answer_query(question)
        st.session_state["qa"] = {
            "question": question,
            "result": result,
            "chunks": chunks,
            "elapsed": time.perf_counter() - start,
        }
    except RuntimeError as exc:
        st.error(f"{exc} — run `python ingest.py` first.")

# --- Sonuç kartları (session_state'ten: expander açılınca kaybolmasın) ---
qa = st.session_state.get("qa")
if qa:
    result = qa["result"]
    body = answer_body(result)
    refused = body.lower().startswith(REFUSAL_PREFIX)

    # Refusal görsel ayrımı: amber sol şerit + etiket; normal cevapta yeşil.
    with st.container(border=True, key="card_refused" if refused else "card_ok"):
        if refused:
            st.markdown('<span class="tag tag-refused">No answer in knowledge base</span>',
                        unsafe_allow_html=True)
        else:
            st.markdown('<span class="tag tag-ok">Answer</span>', unsafe_allow_html=True)
        st.caption(qa["question"])
        st.markdown(body)
        st.markdown(f'<div class="meta">Generated in {qa["elapsed"]:.1f}s</div>',
                    unsafe_allow_html=True)

    # Refusal'da kaynak gösterilmez: "bilmiyorum" deyip belge listelemek çelişkili.
    if not refused and result["sources"]:
        with st.container(border=True):
            st.markdown("**Sources**")
            st.markdown(
                " ".join(f'<span class="src-badge">{s}</span>' for s in result["sources"]),
                unsafe_allow_html=True,
            )

    with st.expander("Retrieved context", expanded=False):
        for chunk in sorted(qa["chunks"], key=lambda c: c.score, reverse=True):
            color = score_color(chunk.score)
            st.markdown(
                f"""
                <div style="margin-bottom:16px">
                  <span class="src-badge">{chunk.source}</span>
                  <div style="display:flex; align-items:center; gap:12px;">
                    <div class="bar-track">
                      <div class="bar-fill" style="width:{chunk.score * 100:.0f}%; background:{color};"></div>
                    </div>
                    <span class="mono" style="min-width:52px; font-size:1.0rem;">{chunk.score:.3f}</span>
                  </div>
                  <div class="chunk-snippet">{html.escape(chunk.content)}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

# --- Bilgi tabanı istatistikleri ---
stats = kb_stats()
if stats:
    docs, chunk_count, dim = stats
    st.markdown(
        f'<div class="meta" style="text-align:center; margin-top:1.2rem">'
        f"{docs} documents · {chunk_count} chunks · {dim}-dim vectors</div>",
        unsafe_allow_html=True,
    )
