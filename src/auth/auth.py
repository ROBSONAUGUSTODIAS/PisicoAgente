import streamlit as st
from database.db import get_user_by_credentials


def login_page() -> None:
    st.markdown(
        """
        <style>
        .login-box { max-width: 400px; margin: 80px auto; padding: 2rem;
                     background: #1E1E1E; border-radius: 12px; }
        </style>
        """,
        unsafe_allow_html=True,
    )

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("## 🧠 PsicolAgente IA")
        st.markdown("#### Acesso ao Sistema")
        st.divider()

        with st.form("login_form", clear_on_submit=False):
            username = st.text_input("👤 Usuário", placeholder="Digite seu usuário")
            password = st.text_input("🔒 Senha", type="password", placeholder="Digite sua senha")
            submitted = st.form_submit_button("Entrar", use_container_width=True)

        if submitted:
            if not username or not password:
                st.error("Preencha usuário e senha.")
                return
            user = get_user_by_credentials(username.strip(), password)
            if user:
                st.session_state.user = user
                st.session_state.logged_in = True
                st.rerun()
            else:
                st.error("❌ Usuário ou senha incorretos.")


def require_login() -> None:
    if not st.session_state.get("logged_in"):
        login_page()
        st.stop()


def require_admin() -> None:
    require_login()
    if st.session_state.user.get("role") != "admin":
        st.error("🚫 Acesso restrito a administradores.")
        st.stop()


def logout() -> None:
    keys_to_clear = ["user", "logged_in", "chat_messages", "current_patient_id"]
    for key in keys_to_clear:
        st.session_state.pop(key, None)
    st.rerun()
