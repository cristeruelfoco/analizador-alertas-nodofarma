import html
import re
from datetime import datetime
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Analizador de Alertas NODOFARMA",
    page_icon="💊",
    layout="wide",
)


def obtener_usuarios_configurados() -> dict:
    usuarios = {}
    if "usuarios" in st.secrets:
        for username, datos in st.secrets["usuarios"].items():
            usuarios[str(username).strip().lower()] = {
                "password": str(datos.get("password", "")),
                "rol": str(datos.get("rol", "usuario")).strip().lower(),
                "nombre": str(datos.get("nombre", username)).strip(),
            }
    if not usuarios and st.secrets.get("APP_PASSWORD", ""):
        usuarios["farmacia"] = {
            "password": str(st.secrets.get("APP_PASSWORD", "")),
            "rol": "admin",
            "nombre": "Farmacia",
        }
    return usuarios


def verificar_acceso():
    if "usuario_actual" not in st.session_state:
        st.session_state.usuario_actual = None

    if st.session_state.usuario_actual is None:
        st.title("Acceso restringido - Analizador NODOFARMA")
        usuarios_cfg = obtener_usuarios_configurados()

        if not usuarios_cfg:
            st.error("No hay usuarios configurados en Secrets (`[usuarios]` o `APP_PASSWORD`).")
            st.stop()

        usuario_ingresado = st.text_input("Usuario:").strip().lower()
        password_ingresada = st.text_input("Contraseña:", type="password")

        if st.button("Entrar"):
            cfg = usuarios_cfg.get(usuario_ingresado)
            if cfg and cfg["password"] and password_ingresada == cfg["password"]:
                st.session_state.usuario_actual = {
                    "username": usuario_ingresado,
                    "nombre": cfg["nombre"],
                    "rol": cfg["rol"],
                }
                st.rerun()
            else:
                st.error("Usuario o contraseña incorrectos.")
        st.stop()


verificar_acceso()

usuario_info = st.session_state.usuario_actual
es_admin = usuario_info["rol"] == "admin"

if "df_alertas" not in st.session_state:
    st.session_state.df_alertas = None
if "tandas_guardadas" not in st.session_state:
    st.session_state.tandas_guardadas = []
if "tanda_activa_id" not in st.session_state:
    st.session_state.tanda_activa_id = None
if "vista_activa" not in st.session_state:
    st.session_state.vista_activa = "alertas"
if "filtro_grado" not in st.session_state:
    st.session_state.filtro_grado = "Todas"
if "texto_alerta_input" not in st.session_state:
    st.session_state.texto_alerta_input = ""

st.markdown(
    """
    <style>
        .tabla-nodofarma {
            width: 100%;
            border-collapse: collapse;
            font-family: sans-serif;
            font-size: 14px;
            margin-top: 8px;
            margin-bottom: 14px;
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
        .derivacion-pequena {
            font-size: 12px;
            line-height: 1.35;
            color: #374151;
            display: block;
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
        .tarjeta-derivacion {
            background-color: #EBF5FB;
            border-left: 5px solid #2471A3;
            padding: 12px 16px;
            border-radius: 6px;
            margin-bottom: 10px;
            color: #1f2937;
        }
        .tarjeta-prmrnm {
            background-color: #EAFAF1;
            border-left: 5px solid #1E8449;
            padding: 12px 16px;
            border-radius: 6px;
            margin-bottom: 10px;
            color: #1f2937;
        }

        /* Colores de los 3 botones principales de navegación */
        div[data-testid="stHorizontalBlock"] > div:nth-child(1) button {
            background-color: #C0392B !important;
            color: #FFFFFF !important;
            border: 1px solid #A93226 !important;
            font-weight: 600;
        }
        div[data-testid="stHorizontalBlock"] > div:nth-child(1) button:hover {
            background-color: #A93226 !important;
            color: #FFFFFF !important;
        }

        div[data-testid="stHorizontalBlock"] > div:nth-child(2) button {
            background-color: #1E8449 !important;
            color: #FFFFFF !important;
            border: 1px solid #196F3D !important;
            font-weight: 600;
        }
        div[data-testid="stHorizontalBlock"] > div:nth-child(2) button:hover {
            background-color: #196F3D !important;
            color: #FFFFFF !important;
        }

        div[data-testid="stHorizontalBlock"] > div:nth-child(3) button {
            background-color: #2471A3 !important;
            color: #FFFFFF !important;
            border: 1px solid #1F618D !important;
            font-weight: 600;
        }
        div[data-testid="stHorizontalBlock"] > div:nth-child(3) button:hover {
            background-color: #1F618D !important;
            color: #FFFFFF !important;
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
    r
