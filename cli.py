"""Komut satırı arayüzü: soruyu alır, cevabı kaynak belge adlarıyla gösterir."""

import sys

import config
import rag
import retrieval

# Refusal cevap metninden tespit ediliyor: sistem promptu reddi sabit bir
# kalıba bağlıyor, dolayısıyla metin modelin gerçekte ne yaptığını söyler.
# Skor eşiği ise ne yapması gerektiğini tahmin ederdi; sınır durumlarda
# ekrandaki kaynak listesi cevapla çelişebilirdi.
REFUSAL_PREFIX = "i don't have that information"


def _display_answer(result: dict) -> None:
    """Cevabı ve (refusal değilse) kaynak listesini yazdırır."""
    # Modelin kendi "Sources:" satırı biçimsel olarak tutarsız; gösterimden
    # düşülüp yerine answer_query'nin programatik sources alanı basılıyor.
    body = "\n".join(
        line
        for line in result["answer"].splitlines()
        if not line.lstrip().lower().startswith("sources:")
    ).strip()
    print(f"\n{body}")

    # "Bilmiyorum" deyip altına belge listelemek çelişkili olurdu.
    if not body.lower().startswith(REFUSAL_PREFIX) and result["sources"]:
        print(f"\nSources: {', '.join(result['sources'])}")


def main() -> None:
    print(f"{config.APP_NAME} — ask a question about the local documents.")
    print("Type 'exit' or 'quit' to leave (Ctrl+C also works).")

    first_question = True
    try:
        while True:
            try:
                question = input("\n> ").strip()
            except EOFError:
                break
            if sys.stdin.isatty() is False and question:
                print(question)  # borulu girdide soru ekranda görünsün diye
            if not question:
                continue
            if question.lower() in {"exit", "quit"}:
                break

            if first_question:
                print("Loading models — the first answer takes noticeably longer...")
                first_question = False

            try:
                result = rag.answer_query(question)
            except RuntimeError as exc:
                # retrieval.py'nin anlaşılır mesajları ("Run ingest.py first.")
                print(f"Error: {exc}")
                continue
            _display_answer(result)
    except KeyboardInterrupt:
        print()
    finally:
        rag.unload_chat_model()
        retrieval.unload_embedding_model()
        print("Models unloaded. Bye.")


if __name__ == "__main__":
    main()
