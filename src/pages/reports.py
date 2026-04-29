import io
import os
import datetime

import streamlit as st
from fpdf import FPDF
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from database.db import get_patients, get_connection, insert_report, get_reports


REPORT_TYPES = [
    "Relatório de Evolução Clínica",
    "Resumo de Perfil Psicológico",
    "Plano Terapêutico Individualizado",
    "Avaliação de Risco (Suicídio / Crise)",
    "Relatório para Encaminhamento",
    "Laudo Psicológico Simplificado",
]


def _pdf_safe(text: str) -> str:
    sanitized = str(text).replace("—", "-").replace("–", "-").replace("•", "-")
    return sanitized.encode("latin-1", errors="replace").decode("latin-1")


def _build_pdf(patient_name: str, report_type: str, content: str) -> io.BytesIO:
    pdf = FPDF()
    pdf.set_margins(20, 20, 20)
    pdf.set_auto_page_break(auto=True, margin=20)
    pdf.add_page()

    # Cabeçalho
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 12, "PsicolAgente IA", ln=True, align="C")
    pdf.set_font("Helvetica", "", 11)
    pdf.cell(0, 8, "Sistema de Apoio Clinico em Psicologia", ln=True, align="C")
    pdf.ln(4)
    pdf.set_draw_color(74, 144, 226)
    pdf.set_line_width(0.8)
    pdf.line(20, pdf.get_y(), 190, pdf.get_y())
    pdf.ln(6)

    # Dados do relatório
    pdf.set_font("Helvetica", "B", 13)
    safe_type = _pdf_safe(report_type)
    pdf.cell(0, 9, safe_type, ln=True)
    pdf.set_font("Helvetica", "", 10)
    safe_name = _pdf_safe(patient_name)
    pdf.cell(0, 7, f"Paciente: {safe_name}", ln=True)
    pdf.cell(0, 7, f"Data de emissao: {datetime.date.today().strftime('%d/%m/%Y')}", ln=True)
    pdf.ln(5)

    # Conteúdo
    pdf.set_font("Helvetica", "", 10)
    safe_content = _pdf_safe(content)
    pdf.multi_cell(0, 6, safe_content)

    # Rodapé
    pdf.ln(10)
    pdf.set_draw_color(200, 200, 200)
    pdf.set_line_width(0.3)
    pdf.line(20, pdf.get_y(), 190, pdf.get_y())
    pdf.ln(3)
    pdf.set_font("Helvetica", "I", 8)
    pdf.cell(
        0, 5,
        _pdf_safe("Documento gerado por PsicolAgente IA - uso restrito ao profissional responsavel."),
        ln=True, align="C",
    )

    buffer = io.BytesIO()
    pdf.output(buffer)
    buffer.seek(0)
    return buffer


def reports_page() -> None:
    if not os.environ.get("OPENAI_API_KEY"):
        st.error("⚠️ OPENAI_API_KEY não configurada.")
        return

    user = st.session_state.user
    st.title("📊 Relatórios de Pacientes")

    tab_gen, tab_saved = st.tabs(["📝 Gerar Relatório", "🗂️ Relatórios Salvos"])

    # ── Geração ──────────────────────────────────────────────────────────────
    with tab_gen:
        patients = get_patients(user["id"])
        if not patients:
            st.info("Cadastre pacientes na seção **Pacientes** antes de gerar relatórios.")
            return

        patient_map = {p["name"]: p for p in patients}

        col1, col2 = st.columns(2)
        with col1:
            selected_name = st.selectbox("Paciente", list(patient_map.keys()))
        with col2:
            report_type = st.selectbox("Tipo de Relatório", REPORT_TYPES)

        extra_context = st.text_area(
            "Informações adicionais para o relatório (opcional)",
            height=100,
            placeholder="Observações recentes, mudanças no quadro, eventos relevantes...",
        )

        if st.button("🤖 Gerar Relatório com IA", use_container_width=True, type="primary"):
            patient = patient_map[selected_name]

            # Histórico recente do paciente
            conn = get_connection()
            c = conn.cursor()
            c.execute(
                "SELECT role, content FROM chat_history WHERE patient_id=? "
                "ORDER BY created_at DESC LIMIT 30",
                (patient["id"],),
            )
            history_rows = c.fetchall()
            conn.close()

            history_text = "\n".join(
                [f"{r['role'].upper()}: {r['content']}" for r in reversed(history_rows)]
            )

            system_msg = (
                "Você é um psicólogo clínico sênior com vasta experiência em elaboração de "
                "documentos técnicos. Redija o relatório em linguagem profissional e ética, "
                "baseando-se apenas nas informações fornecidas. Seja objetivo e estruturado."
            )

            user_msg = (
                f"Elabore um **{report_type}** com base nos dados abaixo.\n\n"
                f"**Dados do Paciente:**\n"
                f"- Nome: {patient['name']}\n"
                f"- Idade: {patient['age']} anos | Sexo: {patient.get('gender') or '—'}\n"
                f"- Diagnóstico/CID: {patient.get('diagnosis') or 'Não informado'}\n"
                f"- Notas clínicas: {patient.get('notes') or 'Não informado'}\n\n"
                f"**Histórico de sessões recentes:**\n{history_text or 'Sem histórico registrado.'}\n\n"
                + (f"**Informações adicionais:** {extra_context}\n\n" if extra_context else "")
                + "Estruture o relatório com seções claras: Identificação, Histórico Clínico, "
                  "Avaliação, Evolução, Conclusão e Recomendações."
            )

            with st.spinner("Gerando relatório..."):
                llm = ChatOpenAI(model_name="gpt-3.5-turbo", temperature=0.3)
                response = llm.invoke([
                    SystemMessage(content=system_msg),
                    HumanMessage(content=user_msg),
                ])
                report_text = response.content

            insert_report(patient["id"], report_type, report_text, user["id"])

            st.subheader("📄 Relatório Gerado")
            st.text_area("", value=report_text, height=450, label_visibility="collapsed")

            pdf_buf = _build_pdf(patient["name"], report_type, report_text)
            fname = f"relatorio_{patient['name'].replace(' ', '_')}_{datetime.date.today()}.pdf"
            st.download_button(
                "⬇️ Baixar PDF",
                data=pdf_buf,
                file_name=fname,
                mime="application/pdf",
                use_container_width=True,
            )

    # ── Salvos ───────────────────────────────────────────────────────────────
    with tab_saved:
        reports = get_reports(user["id"])
        if not reports:
            st.info("Nenhum relatório gerado ainda.")
        else:
            st.caption(f"Total: **{len(reports)}** relatório(s)")
            for r in reports:
                label = f"📋 {r['name']} — {r['title']} ({str(r['created_at'])[:10]})"
                with st.expander(label):
                    st.text_area("", value=r["content"], height=300, key=f"rep_{r['id']}", label_visibility="collapsed")
                    pdf_buf = _build_pdf(r["name"], r["title"], r["content"])
                    st.download_button(
                        "⬇️ Baixar PDF",
                        data=pdf_buf,
                        file_name=f"relatorio_{r['id']}.pdf",
                        mime="application/pdf",
                        key=f"dl_{r['id']}",
                    )
