import streamlit as st

from database.db import get_patients, insert_patient


def patients_page() -> None:
    st.title("👥 Gerenciamento de Pacientes")
    user = st.session_state.user

    tab_list, tab_new = st.tabs(["📋 Lista de Pacientes", "➕ Cadastrar Paciente"])

    # ── Lista ────────────────────────────────────────────────────────────────
    with tab_list:
        patients = get_patients(user["id"])
        if not patients:
            st.info("Nenhum paciente cadastrado. Use a aba **Cadastrar Paciente**.")
        else:
            st.caption(f"Total: **{len(patients)}** paciente(s)")
            for p in patients:
                with st.expander(
                    f"👤 {p['name']} &nbsp;|&nbsp; {p['age']} anos &nbsp;|&nbsp; {p['gender'] or '—'}",
                    expanded=False,
                ):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.markdown(f"**Diagnóstico / CID:** {p['diagnosis'] or '—'}")
                        st.markdown(f"**Cadastrado em:** {str(p['created_at'])[:10]}")
                    with col2:
                        st.markdown("**Notas Clínicas:**")
                        st.text(p["notes"] or "—")

    # ── Cadastro ─────────────────────────────────────────────────────────────
    with tab_new:
        with st.form("new_patient_form", clear_on_submit=True):
            st.subheader("Dados do Paciente")
            col_a, col_b = st.columns(2)
            with col_a:
                name = st.text_input("Nome completo *")
                age = st.number_input("Idade *", min_value=1, max_value=120, value=30)
            with col_b:
                gender = st.selectbox("Sexo", ["—", "Masculino", "Feminino", "Outro", "Prefere não informar"])
                diagnosis = st.text_input("Diagnóstico / CID (ex: F32.1)")

            notes = st.text_area("Notas clínicas iniciais", height=150, placeholder="Queixas principais, histórico relevante...")
            submitted = st.form_submit_button("💾 Cadastrar Paciente", use_container_width=True)

        if submitted:
            if not name.strip():
                st.error("O campo **Nome** é obrigatório.")
            else:
                gender_val = None if gender == "—" else gender
                insert_patient(name.strip(), int(age), gender_val, diagnosis.strip() or None, notes.strip() or None, user["id"])
                st.success(f"✅ Paciente **{name.strip()}** cadastrado com sucesso!")
