import streamlit as st
import pandas as pd

from database.db import insert_document, get_all_documents
from rag.vectorstore import add_documents


def knowledge_base_page() -> None:
    st.title("📚 Base de Conhecimento — RAG")
    st.write(
        "Faça upload de arquivos **Markdown (.md)** para enriquecer as respostas da IA. "
        "Os documentos são fragmentados, vetorizados e armazenados no banco de conhecimento interno."
    )

    user = st.session_state.user

    # ── Upload ────────────────────────────────────────────────────────────────
    st.subheader("📤 Adicionar Documentos")
    uploaded_files = st.file_uploader(
        "Selecione um ou mais arquivos Markdown",
        type=["md"],
        accept_multiple_files=True,
    )

    if uploaded_files:
        if st.button("✅ Indexar na Base de Conhecimento", use_container_width=True):
            texts, metadatas = [], []
            for f in uploaded_files:
                try:
                    content = f.read().decode("utf-8")
                except UnicodeDecodeError:
                    content = f.read().decode("latin-1")
                texts.append(content)
                metadatas.append({"filename": f.name, "uploaded_by": user["username"]})
                insert_document(f.name, content, user["id"])

            with st.spinner("Vetorizando e indexando..."):
                n_chunks = add_documents(texts, metadatas)

            st.success(
                f"✅ {len(uploaded_files)} arquivo(s) indexado(s) → **{n_chunks} fragmentos** adicionados à base."
            )
            st.rerun()

    # ── Lista de documentos ──────────────────────────────────────────────────
    st.divider()
    st.subheader("📄 Documentos Indexados")

    docs = get_all_documents()
    if docs:
        df = pd.DataFrame(docs, columns=["Arquivo", "Enviado por", "Data"])
        df["Data"] = pd.to_datetime(df["Data"]).dt.strftime("%d/%m/%Y %H:%M")
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.caption(f"Total: **{len(docs)}** documento(s) na base.")
    else:
        st.info("Nenhum documento indexado ainda. Faça upload acima.")

    # ── Dica de formato ──────────────────────────────────────────────────────
    st.divider()
    with st.expander("📝 Dicas de formatação Markdown para RAG"):
        st.markdown(
            """
**Boas práticas para documentos de psicologia:**

```markdown
# Título do Protocolo / Tema

## Definição
Texto descritivo claro e objetivo.

## Critérios Diagnósticos
- Item 1
- Item 2

## Técnicas Terapêuticas
### TCC
Descrição da técnica...

## Referências
- DSM-5
- CID-11
```

- Use **headings** (`#`, `##`) para organizar seções
- Evite imagens ou tabelas complexas — foque em texto
- Documentos menores e bem estruturados geram fragmentos de melhor qualidade
"""
        )
