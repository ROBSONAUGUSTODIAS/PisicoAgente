import warnings
import os
import yaml
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

warnings.filterwarnings("ignore", category=DeprecationWarning)

# ── Credenciais ──────────────────────────────────────────────────────────────
# 1) Arquivo .env local (desenvolvimento)
load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# 2) st.secrets (Streamlit Community Cloud) — injeta no os.environ se não existir
_SECRET_KEYS = [
    "OPENAI_API_KEY", "PINECONE_API_KEY", "GOOGLE_API_KEY",
    "SEED_USER_PASSWORD", "SEED_ADMIN_PASSWORD",
]
try:
    for _k in _SECRET_KEYS:
        if _k in st.secrets and not os.environ.get(_k):
            os.environ[_k] = st.secrets[_k]
except Exception:
    pass  # st.secrets não disponível (local sem secrets.toml)

# 3) config.yaml como último fallback (apenas desenvolvimento)
_config_path = Path(__file__).resolve().parent / "config.yaml"
if _config_path.exists() and not os.environ.get("OPENAI_API_KEY"):
    with open(_config_path, "r") as _f:
        _config = yaml.safe_load(_f)
    if _config and _config.get("OPENAI_API_KEY"):
        os.environ["OPENAI_API_KEY"] = _config["OPENAI_API_KEY"]

# ── Configuração da página (deve ser o primeiro comando Streamlit) ────────────
st.set_page_config(
    page_title="PsicolAgente IA",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Banco de dados ───────────────────────────────────────────────────────────
from database.db import init_db   # noqa: E402
init_db()

# ── Autenticação ─────────────────────────────────────────────────────────────
from auth.auth import require_login, require_admin, logout   # noqa: E402
require_login()

# ── Páginas ──────────────────────────────────────────────────────────────────
from pages.chat import chat_page                      # noqa: E402
from pages.knowledge_base import knowledge_base_page  # noqa: E402
from pages.patients import patients_page              # noqa: E402
from pages.reports import reports_page                # noqa: E402
from pages.admin import admin_page                    # noqa: E402

# ── Sidebar de navegação ─────────────────────────────────────────────────────
user = st.session_state.user
_assets = Path(__file__).resolve().parent / "assets" / "PsicoAgenteAI.jpg"

with st.sidebar:
    if _assets.exists():
        st.image(str(_assets), width=140)
    else:
        st.markdown("## 🧠 PsicolAgente IA")

    st.markdown(f"**👤 {user['username']}**")
    st.caption(f"Perfil: `{user['role']}`")
    st.divider()

    _pages = {
        "💬 Chat": "chat",
        "👥 Pacientes": "patients",
        "📚 Base de Conhecimento": "knowledge_base",
        "📊 Relatórios": "reports",
    }
    if str(user.get("role", "")).lower() == "admin":
        _pages["⚙️ Admin"] = "admin"

    _selected = st.radio(
        "Navegação",
        list(_pages.keys()),
        label_visibility="collapsed",
    )
    if str(user.get("role", "")).lower() != "admin":
        st.button("⚙️ Admin (somente administrador)", disabled=True, use_container_width=True)
    st.divider()
    if st.button("🚪 Sair", use_container_width=True):
        logout()

# ── Roteamento ────────────────────────────────────────────────────────────────
_page_key = _pages[_selected]

if _page_key == "chat":
    chat_page()
elif _page_key == "patients":
    patients_page()
elif _page_key == "knowledge_base":
    knowledge_base_page()
elif _page_key == "reports":
    reports_page()
elif _page_key == "admin":
    require_admin()
    admin_page()
