import re
import html
import pandas as pd
import streamlit as st

# ==========================================
# 1. CONFIGURACIÓN DE PÁGINA Y SEGURIDAD
# ==========================================
st.set_page_config(
    page_title="Analizador de Alertas NODOFARMA",
    page_icon="💊",
    layout="wide"
)

def verificar_acceso():
    if "autenticado" not in st.session_state:
        st.session_state.autenticado = False

    if not st.session_state.autenticado:
        st.title("🔒 Acceso restringido - Analizador NODOFARMA")
        password_ingresada = st.text_input("Introduce la contraseña de acceso:", type="password")
        if st.button("Entrar"):
            password_correcta = st.secrets.get("APP_PASSWORD", "")
            if password_ingresada == password_correcta and password_correcta != "":
                st.session_state.autenticado = True
                st.rerun()
            else:
                st.error("Contraseña incorrecta.")
        st.stop()

verificar_acceso()

# ==========================================
# 2. ESTILOS CSS (TABLA LEGIBLE Y COLORES)
# ==========================================
st.markdown("""
<style>
    .tabla-nodofarma {
        width: 100%;
        border-collapse: collapse;
        font-family: sans-serif;
        font-size: 14px;
        margin-top: 10px;
        margin-bottom: 20px;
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
        white-space: normal;
        word-wrap: break-word;
        color: #1f2937;
    }
    .fila-alta {
        background-color: #FADBD8; /* Rosa pastel */
    }
    .fila-media {
        background-color: #FCF3CF; /* Amarillo pastel */
    }
    .fila-baja {
        background-color: #D4EFDF; /* Verde pastel */
    }
    .leyenda-container {
        display: flex;
        gap: 20px;
        align-items: center;
        margin-bottom: 12px;
        padding: 8px 12px;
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
        border: 1px solid #bbb;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. MOTOR DE SEPARACIÓN Y EXTRACCIÓN
# ==========================================

# Patrón que detecta el inicio exacto de cada alerta al comienzo de una línea,
# tolerando prefijos pegados como "image", "icono", etc.
PATRON_INICIO_ALERTA = re.compile(
    r"(?m)^[ \t]*(?:image|img|icono|icon)?[ \t]*"
    r"(INTERACCI[ÓO]N|CONTRAINDICACI[ÓO]N|PRECAUCI[ÓO]N|REACCI[ÓO]N\s+ADVERSA|DUPLICIDAD)\b"
)

def normalizar_tipo(tipo_raw: str) -> str:
    t = tipo_raw.upper().strip()
    if "INTERACCI" in t:
        return "Interacción"
    if "CONTRAINDICACI" in t:
        return "Contraindicación"
    if "PRECAUCI" in t:
        return "Precaución"
    if "REACCI" in t:
        return "Reacción adversa"
    if "DUPLICIDAD" in t:
        return "Duplicidad"
    return tipo_raw.capitalize()

def limpiar_nombre_farmaco(linea: str) -> str:
    # Limpia códigos nacionales o textos auxiliares si vienen pegados, manteniendo el nombre comercial/principio
    texto = re.sub(r"\b\d{6}\.\d\b", "", linea)  # Quita CN tipo 654321.0
    texto = re.sub(r"\s+", " ", texto).strip(" -•\t")
    return texto

def extraer_bloques(texto_completo: str) -> list:
    """
    Divide el texto pegado en bloques independientes buscando cada encabezado
    de inicio de alerta en mayúsculas.
    """
    texto = texto_completo.replace("\r\n", "\n").replace("\r", "\n")
    coincidencias = list(PATRON_INICIO_ALERTA.finditer(texto))

    if not coincidencias:
        return []

    bloques = []
    for i, match in enumerate(coincidencias):
        inicio = match.start()
        fin = coincidencias[i + 1].start() if i + 1 < len(coincidencias) else len(texto)
        bloque_texto = texto[inicio:fin].strip()
        tipo_detectado = normalizar_tipo(match.group(1))
        bloques.append((tipo_detectado, bloque_texto))

    return bloques

def generar_resumen_e_importancia(tipo: str, farmacos: str, motivo: str, cuerpo: str) -> tuple:
    """
    Genera una explicación breve (máx. 2 líneas) y asigna importancia orientativa
    sin inventar recomendaciones clínicas.
    """
    f_low = farmacos.lower()
    m_low = motivo.lower()
    c_low = cuerpo.lower()

    # Reglas específicas orientativas basadas en combinaciones conocidas
    if ("citalopram" in f_low or "escitalopram" in f_low) and "apixaban" in f_low.replace("á", "a"):
        return ("Alta", "Posible aumento del riesgo de hemorragia por el uso conjunto de ISRS y anticoagulante.")

    if "metamizol" in f_low and "furosemida" in f_low:
        return ("Media", "Posible reducción del efecto diurético y antihipertensivo de la furosemida.")

    if "bisoprolol" in f_low and "linagliptina" in f_low:
        return ("Media", "Posible enmascaramiento de los síntomas de hipoglucemia (como taquicardia o temblor).")

    if ("natecal" in f_low or "calcio" in m_low) and ("alendron" in f_low.replace("ó", "o") or "bisfosfonato" in m_low):
        return ("Media", "Las sales de calcio pueden reducir la absorción del ácido alendrónico y disminuir su eficacia.")

    if "metamizol" in f_low and "angina" in m_low:
        return ("Media", "Precaución en pacientes con angina de pecho por el posible riesgo de hipotensión inducida por metamizol.")

    if "metamizol" in f_low and ("cardiopatía isquémica" in m_low or "cardiopatia isquemica" in m_low):
        return ("Media", "Precaución en cardiopatía isquémica por el posible efecto hipotensor del metamizol.")

    if "alipza" in f_low and ("cirugía" in m_low or "cirugia" in m_low):
        return ("Alta", "Contraindicación relacionada con cirugía mayor por el riesgo aumentado de miopatía o rabdomiólisis.")

    if "alendron" in f_low.replace("ó", "o") and "diabetes" in m_low:
        # Extraer pista concreta del cuerpo si existe, o explicar la precaución
        if "esof" in c_low or "gastro" in c_low or "mucosa" in c_low:
            return ("Media", "Precaución en pacientes diabéticos por posible mayor susceptibilidad a alteraciones gastrointestinales o esofágicas.")
        return ("Media", "Precaución en diabetes mellitus; valorar tolerancia gastrointestinal y evolución clínica según ficha técnica.")

    # Reglas generales según tipo de alerta
    if tipo == "Contraindicación":
        return ("Alta", f"Uso contraindicado en presencia de {motivo.lower()}; requiere revisión farmacéutica prioritaria.")

    if tipo == "Interacción":
        imp = "Alta" if "grave" in c_low or "alta" in c_low else "Media"
        return (imp, f"Posible interacción clínica ({motivo.lower()}) entre los fármacos implicados; valorar relevancia y pauta.")

    if tipo == "Duplicidad":
        return ("Media", "Comprobar si existe duplicidad terapéutica real de principios activos, dosis o pauta de administración.")

    if tipo == "Reacción adversa":
        return ("Baja", f"Alerta sobre posible aparición de {motivo.lower()} asociada al tratamiento; vigilar si se presenta en el paciente.")

    # Precaución genérica
    return ("Media", f"Precaución de uso en pacientes con {motivo.lower()}; valorar relación beneficio-riesgo.")

def analizar_bloque(tipo: str, bloque_texto: str) -> dict:
    """
    Extrae fármacos, motivo,
