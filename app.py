"""Streamlit web arayüzü: cli.py ile aynı pipeline'ın görsel sarmalayıcısı.

rag.py / retrieval.py / cli.py'a dokunmaz; CLI çalışmaya devam eder.
"""

import streamlit as st

import rag
import retrieval

# cli.py ile aynı refusal tespiti: sistem promptunun sabit kalıbı,
# modelin gerçekte reddedip reddetmediğini metinden söyler.
REFUSAL_PREFIX = "i don't have that information"

st.set_page_config(page_title="Local RAG Assistant", page_icon="📚", layout="centered")

# Az ve hedefli CSS: video kaydında okunabilirlik için taban fontu büyük,
# skor rozetleri belirgin, kartlarda yumuşak köşe + hafif gölge.
# Glassmorphism/gradyan/animasyon bilinçli olarak yok.
st.markdown(
    """
    <style>
    html { font-size: 17px; }
    .stMarkdown p, .stMarkdown li { font-size: 1.07rem; line-height: 1.65; }
    div[data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 14px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.06);
        background: #FFFFFF;
    }
    .score-badge {
        display: inline-block;
        background: #EEF2FF;
        color: #4F46E5;
        border: 1px solid #C7D2FE;
        border-radius: 999px;
        padding: 2px 12px;
        font-weight: 700;
        font-size: 1.0rem;
        font-variant-numeric: tabular-nums;
    }
    .source-chip {
        display: inline-block;
        background: #F1F3F6;
        border: 1px solid #E2E5EA;
        border-radius: 8px;
        padding: 3px 10px;
        font-size: 1.0rem;
        margin-right: 8px;
    }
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


def answer_body(result: dict) -> str:
    """Modelin tutarsız biçimli 'Sources:' satırını cevaptan düşürür."""
    return "\n".join(
        line
        for line in result["answer"].splitlines()
        if not line.lstrip().lower().startswith("sources:")
    ).strip()


st.title("📚 Local RAG Assistant")
st.caption("Fully offline question answering over local documents — Foundry Local + SQLite")

# --- Soru kartı ---
with st.form("ask_form"):
    question = st.text_input(
        "Your question",
        placeholder="e.g. How do I install Foundry Local on Windows?",
    )
    submitted = st.form_submit_button("Ask", type="primary")

if submitted and question.strip():
    load_models()
    try:
        # İki aşamalı bekleme: retrieval ayrı çağrılıyor ki hem spinner
        # gerçek işi yansıtsın hem de bağlam paneli chunk metinlerine sahip
        # olsun (answer_query'nin chunks_used alanı metin içermiyor).
        # answer_query retrieval'ı içinde tekrarlar; sorgu embedding'i
        # üretim süresinin yanında ihmal edilebilir.
        with st.spinner("Searching documents..."):
            chunks = retrieval.get_top_chunks(question.strip())
        with st.spinner("Generating answer..."):
            result = rag.answer_query(question.strip())
        st.session_state["qa"] = {"question": question.strip(), "result": result, "chunks": chunks}
    except RuntimeError as exc:
        st.error(f"{exc} — run `python ingest.py` first.")

# --- Sonuç kartları (session_state'ten: expander açılınca kaybolmasın) ---
qa = st.session_state.get("qa")
if qa:
    result = qa["result"]
    body = answer_body(result)
    refused = body.lower().startswith(REFUSAL_PREFIX)

    with st.container(border=True):
        st.markdown("#### Answer")
        st.caption(qa["question"])
        st.markdown(body)

    # Refusal'da kaynak gösterilmez: "bilmiyorum" deyip belge listelemek çelişkili.
    if not refused and result["sources"]:
        with st.container(border=True):
            st.markdown("#### Sources")
            st.markdown(
                " ".join(f'<span class="source-chip">📄 {s}</span>' for s in result["sources"]),
                unsafe_allow_html=True,
            )

    with st.expander("🔍 Retrieved context", expanded=False):
        for chunk in sorted(qa["chunks"], key=lambda c: c.score, reverse=True):
            left, right = st.columns([1, 5], vertical_alignment="center")
            with left:
                st.markdown(f'<span class="score-badge">{chunk.score:.3f}</span>', unsafe_allow_html=True)
            with right:
                st.markdown(f"**{chunk.source}**")
            st.markdown(chunk.content)
            st.divider()
