import streamlit as st
import pandas as pd

from auth.auth import require_admin
from database.db import get_all_users, get_stats, get_all_documents, insert_user


def admin_page() -> None:
    require_admin()
    st.title("⚙️ Painel Administrativo")

    tab_users, tab_stats, tab_docs = st.tabs(
        ["👥 Usuários", "📊 Estatísticas do Sistema", "📄 Documentos RAG"]
    )

    # ── Usuários ─────────────────────────────────────────────────────────────
    with tab_users:
        users = get_all_users()
        df = pd.DataFrame(users)
        df.columns = ["ID", "Usuário", "Perfil", "Criado em"]
        df["Criado em"] = pd.to_datetime(df["Criado em"]).dt.strftime("%d/%m/%Y %H:%M")
        st.dataframe(df, use_container_width=True, hide_index=True)

        st.divider()
        st.subheader("➕ Criar Novo Usuário")
        with st.form("create_user_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            with col1:
                new_username = st.text_input("Usuário")
                new_role = st.selectbox("Perfil", ["user", "admin"])
            with col2:
                new_password = st.text_input("Senha", type="password")
                new_password2 = st.text_input("Confirmar Senha", type="password")

            if st.form_submit_button("Criar Usuário", use_container_width=True):
                if not new_username or not new_password:
                    st.error("Preencha todos os campos.")
                elif new_password != new_password2:
                    st.error("As senhas não coincidem.")
                else:
                    try:
                        insert_user(new_username.strip(), new_password, new_role)
                        st.success(f"✅ Usuário **{new_username}** criado com perfil **{new_role}**.")
                        st.rerun()
                    except Exception as e:
                        if "UNIQUE" in str(e):
                            st.error("Usuário já existe.")
                        else:
                            st.error(f"Erro: {e}")

    # ── Estatísticas ─────────────────────────────────────────────────────────
    with tab_stats:
        stats = get_stats()
        col1, col2, col3 = st.columns(3)
        col1.metric("👤 Usuários", stats["users"])
        col2.metric("🧑‍⚕️ Pacientes", stats["patients"])
        col3.metric("📄 Documentos RAG", stats["documents"])

        col4, col5 = st.columns(2)
        col4.metric("💬 Mensagens no Chat", stats["chat_history"])
        col5.metric("📊 Relatórios Gerados", stats["reports"])

    # ── Documentos ───────────────────────────────────────────────────────────
    with tab_docs:
        docs = get_all_documents()
        if docs:
            df = pd.DataFrame(docs)
            df.columns = ["Arquivo", "Enviado por", "Data"]
            df["Data"] = pd.to_datetime(df["Data"]).dt.strftime("%d/%m/%Y %H:%M")
            st.dataframe(df, use_container_width=True, hide_index=True)
            st.caption(f"Total: **{len(docs)}** documento(s) indexado(s).")
        else:
            st.info("Nenhum documento na base de conhecimento.")
