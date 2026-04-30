import os
import streamlit as st
from openai import RateLimitError
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage

from database.db import get_patients, get_chat_history, save_message, clear_chat_history, get_connection
from rag.vectorstore import search


def _compact_repeated_messages(messages: list[dict]) -> list[dict]:
    """Remove repetições consecutivas idênticas para evitar poluição visual do chat."""
    compacted = []
    last_key = None
    for msg in messages:
        role = (msg.get("role") or "").strip()
        content = (msg.get("content") or "").strip()
        key = (role, content)
        if key == last_key:
            continue
        compacted.append({"role": role, "content": content})
        last_key = key
    return compacted


def _is_duplicate_user_prompt(messages: list[dict], prompt: str) -> bool:
    if not messages:
        return False
    last = messages[-1]
    if last.get("role") != "user":
        return False
    return (last.get("content") or "").strip().lower() == prompt.strip().lower()


def _patient_context(patient_id: int) -> str:
    if not patient_id:
        return ""
    conn = get_connection()
    c = conn.cursor()
    c.execute(
        "SELECT name, age, gender, diagnosis, notes FROM patients WHERE id=?",
        (patient_id,),
    )
    p = c.fetchone()
    conn.close()
    if not p:
        return ""
    return (
        f"\nPaciente em atendimento:\n"
        f"  Nome: {p['name']}\n"
        f"  Idade: {p['age']} anos | Sexo: {p['gender'] or '—'}\n"
        f"  Diagnóstico/CID: {p['diagnosis'] or '—'}\n"
        f"  Notas clínicas: {p['notes'] or '—'}"
    )


def chat_page() -> None:
    if not os.environ.get("OPENAI_API_KEY"):
        st.error("⚠️ OPENAI_API_KEY não configurada. Adicione ao arquivo .env e reinicie.")
        return

    user = st.session_state.user
    patients = get_patients(user["id"])

    # ── Sidebar ──────────────────────────────────────────────────────────────
    with st.sidebar:
        st.subheader("📋 Contexto da Consulta")
        patient_options = {"Consulta Geral": None}
        for p in patients:
            patient_options[p["name"]] = p["id"]

        selected_name = st.selectbox(
            "Selecionar Paciente", list(patient_options.keys()), key="patient_selector"
        )
        selected_patient_id = patient_options[selected_name]

        # Detecta troca de paciente → recarrega histórico
        if st.session_state.get("current_patient_id") != selected_patient_id:
            st.session_state.current_patient_id = selected_patient_id
            st.session_state.chat_messages = []

        if st.button("📜 Carregar Histórico", use_container_width=True):
            history = get_chat_history(user["id"], selected_patient_id)
            st.session_state.chat_messages = _compact_repeated_messages(history)
            st.rerun()

        if st.button("🗑️ Limpar Conversa", use_container_width=True):
            clear_chat_history(user["id"], selected_patient_id)
            st.session_state.chat_messages = []
            st.rerun()

        st.divider()
        st.caption("💡 A IA usa documentos indexados na Base de Conhecimento para enriquecer as respostas (RAG).")

    # ── Inicializa histórico ─────────────────────────────────────────────────
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []
        st.session_state.current_patient_id = selected_patient_id

    st.title("💬 Chat — Especialista em Psicologia Clínica")
    if selected_name != "Consulta Geral":
        st.caption(f"Sessão vinculada ao paciente: **{selected_name}**")

    # ── Renderiza histórico ──────────────────────────────────────────────────
    for msg in st.session_state.chat_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # ── Input do usuário ─────────────────────────────────────────────────────
    if prompt := st.chat_input("Digite sua pergunta ou observação clínica..."):
        if _is_duplicate_user_prompt(st.session_state.chat_messages, prompt):
            st.info("Mensagem repetida detectada. Aguarde a resposta ou envie uma nova pergunta.")
            return

        with st.chat_message("user"):
            st.markdown(prompt)
        st.session_state.chat_messages.append({"role": "user", "content": prompt})
        save_message(user["id"], selected_patient_id, "user", prompt)

        # RAG — busca contexto relevante
        rag_docs = search(prompt)
        rag_context = (
            "\n\n".join([f"[Fonte: {d.metadata.get('filename','—')}]\n{d.page_content}" for d in rag_docs])
            if rag_docs
            else ""
        )

        # System prompt
        system_content = (
            "Você é um especialista em psicologia clínica avançada com sólida formação em TCC, "
            "psicanálise e abordagens humanistas.\n"
            "Responda de forma clara, empática e fundamentada em evidências científicas.\n"
            "Quando relevante, sugira estratégias práticas e técnicas terapêuticas.\n"
            "Nunca substitua atendimento profissional — reforce isso quando apropriado."
        )

        patient_ctx = _patient_context(selected_patient_id)
        if patient_ctx:
            system_content += f"\n\n{patient_ctx}"

        if rag_context:
            system_content += f"\n\nBase de conhecimento indexada (use como referência):\n{rag_context}"

        # Histórico para o LLM (últimas 20 mensagens para controlar tokens)
        messages = [SystemMessage(content=system_content)]
        history_window = st.session_state.chat_messages[:-1][-20:]
        for m in history_window:
            if m["role"] == "user":
                messages.append(HumanMessage(content=m["content"]))
            else:
                messages.append(AIMessage(content=m["content"]))
        messages.append(HumanMessage(content=prompt))

        # Gera resposta
        answer = None
        error_msg = None

        with st.spinner("Consultando especialista..."):
            try:
                llm = ChatOpenAI(model_name="gpt-3.5-turbo", temperature=0.7)
                response = llm.invoke(messages)
                answer = response.content
            except RateLimitError:
                error_msg = (
                    "⚠️ O limite de tokens da API foi atingido no momento. "
                    "Tente novamente em instantes."
                )
            except Exception:
                error_msg = (
                    "⚠️ Não foi possível gerar a resposta agora. "
                    "Tente novamente em alguns instantes."
                )

        if answer:
            with st.chat_message("assistant"):
                st.markdown(answer)
            st.session_state.chat_messages.append({"role": "assistant", "content": answer})
            save_message(user["id"], selected_patient_id, "assistant", answer)
        elif error_msg:
            st.warning(error_msg)
