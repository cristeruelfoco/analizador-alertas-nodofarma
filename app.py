import hashlib
import html
import re
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Analizador de Alertas NODOFARMA",
    page_icon="💊",
    layout="wide",
)


def verificar_acceso():
    if "autenticado" not in st.session_state:
        st.session_state.autenticado = False

    if not st.session_state.autenticado:
        st.title("Acceso restringido - Analizador NODOFARMA")
        password_ingresada = st.text_input("Introduce la contraseña de acceso:", type="password")
        if st.button("Entrar"):
            password_correcta = st.secrets.get("APP_PASSWORD", "")
            if password_correcta and password_ingresada == password_correcta:
                st.session_state.autenticado = True
                st.rerun()
            else:
                st.error("Contraseña incorrecta.")
        st.stop()


verificar_acceso()

st.markdown(
    """
    <style>
        .tabla-nodofarma {
            width: 100%;
            border-collapse: collapse;
            font-family: sans-serif;
            font-size: 14px;
            margin-top: 10px;
            margin-bottom: 20px;
            table-layout: fixed;
        }
        .tabla-nodofarma th {
            background-color: #2c3e50;
            color: white;
            text-align: left;
            padding: 10px 12px;
            border: 1px solid #ddd;
        }
        .tabla-nodofarma td {
            padding: 10px 12px;
            border: 1px solid #ccc;
            vertical-align: top;
            white-space: normal !important;
            text-overflow: clip !important;
            overflow: visible !important;
            overflow-wrap: break-word;
            word-break: break-word;
            color: #1f2937;
        }
        .fila-importante {
            background-color: #FADBD8;
        }
        .fila-media {
            background-color: #FCF3CF;
        }
        .fila-sin-importancia {
            background-color: #D4EFDF;
        }
        .leyenda-container {
            display: flex;
            flex-wrap: wrap;
            gap: 20px;
            align-items: center;
            margin-bottom: 12px;
            padding: 10px 14px;
            background-color: #f8f9fa;
            border-radius: 6px;
            border: 1px solid #e5e7eb;
            font-size: 14px;
        }
        .caja-color {
            display: inline-block;
            width: 16px;
            height: 16px;
            border-radius: 3px;
            margin-right: 6px;
            vertical-align: middle;
            border: 1px solid #9ca3af;
        }
        .badge-farmaco {
            display: inline-block;
            padding: 2px 7px;
            margin: 2px 2px;
            border-radius: 5px;
            font-size: 13px;
            font-weight: 500;
            border: 1px solid rgba(0, 0, 0, 0.14);
            color: #111827;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

PATRON_INICIO_ALERTA = re.compile(
    r"(?:^|\n)[ \t]*(?:image|img|icono|icon)?[ \t]*"
    r"(INTERACCI[ÓO]N|CONTRAINDICACI[ÓO]N|PRECAUCI[ÓO]N|REACCI[ÓO]N\s+ADVERSA|DUPLICIDAD)",
    re.IGNORECASE,
)

FORMAS_FARMACEUTICAS = (
    r"COMPRIMIDOS\s+RECUBIERTOS(?:\s+CON\s+PELICULA)?|"
    r"COMPRIMIDOS\s+BUCODISPERSABLES|"
    r"COMPRIMIDOS\s+EFERVESCENTES|"
    r"COMPRIMIDOS\s+MASTICABLES|"
    r"COMPRIMIDOS\s+DISPERSABLES|"
    r"COMPRIMIDOS\s+LIBERACION\s+PROLONGADA|"
    r"COMPRIMIDOS|"
    r"CAPSULAS\s+DURAS|"
    r"CAPSULAS\s+BLANDAS|"
    r"CAPSULAS\s+GASTRORRESISTENTES|"
    r"CAPSULAS|"
    r"SOBRES\s+MONODOSIS|"
    r"SOBRES|"
    r"SOLUCION\s+ORAL|"
    r"SOLUCION\s+INYECTABLE|"
    r"SUSPENSION\s+ORAL|"
    r"GOTAS\s+ORALES|"
    r"PARCHES\s+TRANSDERMICOS|"
    r"INHALADOR|"
    r"COLIRIO|"
    r"POMADA|"
    r"CREMA|"
    r"GEL|"
    r"JARABE"
)

PATRON_CORTE_FORMA = re.compile(rf"({FORMAS_FARMACEUTICAS})(?=[A-ZÁÉÍÓÚÑ0-9])")

# Paleta de colores suaves para distinguir fármacos implicados
PALETA_FARMACOS = [
    "#D6EAF8",  # Azul claro suave
    "#E8DAEF",  # Lila claro suave
    "#D1F2EB",  # Turquesa claro suave
    "#FDEBD0",  # Naranja melocotón suave
    "#EAEDED",  # Gris perla suave
    "#F9E79F",  # Amarillo suave
    "#FAD7A0",  # Ámbar suave
    "#D5F5E3",  # Menta suave
]

COLORES_FIJOS_FARMACOS = {
    "citalopram": "#D6EAF8",
    "escitalopram": "#D6EAF8",
    "furosemida": "#E8DAEF",
    "metamizol": "#D1F2EB",
    "bisoprolol": "#FDEBD0",
    "linagliptina": "#F9E79F",
    "natecal": "#FAD7A0",
    "alendronico": "#D5F5E3",
    "alipza": "#EAEDED",
}
