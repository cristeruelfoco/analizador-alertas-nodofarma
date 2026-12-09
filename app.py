
import streamlit as st

st.set_page_config(
    page_title="Analizador de alertas NODOFARMA",
    page_icon="💊",
    layout="wide"
)

# CONTROL DE ACCESO
if "autenticado" not in st.session_state:
    st.session_state.autenticado = False

if not st.session_state.autenticado:
    st.title("💊 Analizador de alertas NODOFARMA")
    st.subheader("Acceso para farmacéuticos")

    password = st.text_input(
        "Introduce la contraseña de acceso:",
        type="password"
    )

    if st.button("Entrar", type="primary"):
        if password == st.secrets["APP_PASSWORD"]:
            st.session_state.autenticado = True
            st.rerun()
        else:
            st.error("Contraseña incorrecta.")

    st.stop()

# APLICACIÓN
st.title("💊 Analizador de alertas NODOFARMA")
st.subheader("Colegio Oficial de Farmacéuticos de Teruel")

st.write(
    "Herramienta para clasificar, agrupar y resumir "
    "las alertas generadas en NODOFARMA Asistencial."
)

st.divider()

st.markdown("### 1. Introducir alertas")

texto_alertas = st.text_area(
    "Pega aquí el texto copiado de NODOFARMA:",
    height=300,
    placeholder="Pega aquí las alertas..."
)

if st.button("Analizar alertas", type="primary"):
    if not texto_alertas.strip():
        st.warning("Primero debes pegar las alertas.")
    else:
        st.info(
            "Texto recibido. Próximamente incorporaremos "
            "la clasificación y agrupación automática."
        )

st.divider()

st.caption(
    "No introducir datos identificativos de pacientes."
)

