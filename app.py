
import streamlit as st

st.set_page_config(
    page_title="Analizador de alertas NODOFARMA",
    page_icon="💊",
    layout="wide"
)

# Título de la aplicación
st.title("💊 Analizador de alertas NODOFARMA")
st.subheader("Colegio Oficial de Farmacéuticos de Teruel")

st.write(
    "Herramienta para clasificar, agrupar y resumir "
    "las alertas generadas en NODOFARMA Asistencial."
)

st.divider()

# Zona para introducir las alertas
st.markdown("### 1. Introducir alertas")

texto_alertas = st.text_area(
    "Pega aquí el texto copiado de NODOFARMA:",
    height=300,
    placeholder="Pega aquí las alertas..."
)

# Botón de análisis
if st.button("Analizar alertas", type="primary"):
    if not texto_alertas.strip():
        st.warning("Primero debes pegar las alertas.")
    else:
        st.info(
            "Texto recibido. En el siguiente paso "
            "incorporaremos el sistema de clasificación y agrupación."
        )

st.divider()

st.caption(
    "Herramienta de apoyo para profesionales farmacéuticos. "
    "No introducir datos identificativos de pacientes."
)
