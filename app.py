"""Assistant conversationnel – interface Streamlit + Ollama.

Lancement : streamlit run app.py
"""
import streamlit as st

import config
import llm
from utils.history import ConversationHistory

st.set_page_config(page_title="Assistant LLM local", page_icon="🤖", layout="centered")

# ---------- État de session ----------
if "history" not in st.session_state:
    st.session_state.history = ConversationHistory(config.DEFAULT_SYSTEM_PROMPT)
if "stats" not in st.session_state:
    st.session_state.stats = {"questions": 0, "tokens": 0, "last_tps": 0}

history: ConversationHistory = st.session_state.history

# ---------- Barre latérale ----------
with st.sidebar:
    st.header("⚙️ Paramètres")

    try:
        models = llm.list_models()
    except llm.OllamaError as e:
        models = []
        st.error(str(e))

    if models:
        index = models.index(config.DEFAULT_MODEL) if config.DEFAULT_MODEL in models else 0
        model = st.selectbox("Modèle LLM", models, index=index)
    else:
        model = st.text_input("Modèle LLM", config.DEFAULT_MODEL)
        st.caption("Aucun modèle détecté : `ollama pull llama3.2`")

    temperature = st.slider("Température", 0.0, 1.5, config.DEFAULT_TEMPERATURE, 0.05)

    system_prompt = st.text_area("Prompt système", history.system_prompt, height=150)
    history.system_prompt = system_prompt

    if st.button("🗑️ Nouvelle conversation", use_container_width=True):
        history.reset()
        st.session_state.stats = {"questions": 0, "tokens": 0, "last_tps": 0}
        st.rerun()

    if len(history):
        st.download_button(
            "💾 Exporter en TXT",
            history.export_txt(model),
            file_name="conversation.txt",
            use_container_width=True,
        )

    st.divider()
    st.subheader("📊 Statistiques")
    s = st.session_state.stats
    st.metric("Questions posées", s["questions"])
    st.metric("Tokens générés", s["tokens"])
    st.metric("Dernière vitesse", f"{s['last_tps']} tok/s")

    if model and models:
        with st.expander("ℹ️ Infos sur le modèle"):
            try:
                info = llm.model_info(model).get("details", {})
                st.write(
                    {
                        "famille": info.get("family"),
                        "paramètres": info.get("parameter_size"),
                        "quantification": info.get("quantization_level"),
                        "format": info.get("format"),
                    }
                )
            except llm.OllamaError as e:
                st.warning(str(e))

# ---------- Zone de conversation ----------
st.title("🤖 Assistant conversationnel local")
st.caption(f"Propulsé par Ollama • modèle : `{model}`")

for m in history.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

if question := st.chat_input("Posez votre question..."):
    with st.chat_message("user"):
        st.markdown(question)
    history.add_user(question)

    with st.chat_message("assistant"):
        gen_stats: dict = {}
        try:
            answer = st.write_stream(
                llm.chat_stream(model, history.to_api_messages(), temperature, gen_stats)
            )
            history.add_assistant(answer)
            st.session_state.stats["questions"] += 1
            st.session_state.stats["tokens"] += gen_stats.get("tokens", 0)
            st.session_state.stats["last_tps"] = gen_stats.get("tokens_per_s", 0)
            st.rerun()
        except llm.OllamaError as e:
            history.messages.pop()  # on retire la question restée sans réponse
            st.error(f"❌ {e}")
