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
    .fila-importante {
        background-color: #FADBD8; /* Rojo/rosa pastel */
    }
    .fila-media {
        background-color: #FCF3CF; /* Amarillo pastel */
    }
    .fila-sin-importancia {
        background-color: #D4EFDF; /* Verde pastel */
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
</style>
""", unsafe_allow_html=True)

# ==========================================
# 3. MOTOR DE SEPARACIÓN Y EXTRACCIÓN REAL
# ==========================================

PATRON_INICIO_ALERTA = re.compile(
    r"(?:^|\n)[ \t]*(?:image|img|icono|icon)?[ \t]*"
    r"(INTERACCI[ÓO]N|CONTRAINDICACI[ÓO]N|PRECAUCI[ÓO]N|REACCI[ÓO]N\s+ADVERSA|DUPLICIDAD)",
    re.IGNORECASE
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

def extraer_bloques(texto_completo: str) -> list:
    texto = texto_completo.replace("\r\n", "\n").replace("\r", "\n").strip()
    coincidencias = list(PATRON_INICIO_ALERTA.finditer(texto))

    if not coincidencias:
        return []

    bloques = []
    for i, match in enumerate(coincidencias):
        inicio = match.start(1)
        fin = coincidencias[i + 1].start() if i + 1 < len(coincidencias) else len(texto)
        bloque_texto = texto[inicio:fin].strip()
        tipo_detectado = normalizar_tipo(match.group(1))
        bloques.append((tipo_detectado, bloque_texto))

    return bloques

def separar_elementos_pegados(cadena_encabezado: str) -> list:
    marcada = PATRON_CORTE_FORMA.sub(r"\1|||", cadena_encabezado)
    return [p.strip(" -•\t\n") for p in marcada.split("|||") if p.strip()]

def extraer_resumen_del_texto(tipo: str, motivo: str, cuerpo: str) -> str:
    """
    Extrae un resumen breve a partir del propio texto de NODOFARMA
    (especialmente de la sección IMPORTANCIA si existe) sin inventar datos.
    """
    cuerpo_limpio = re.sub(r"\s+", " ", cuerpo).strip()

    # Buscar el bloque IMPORTANCIA en interacciones
    match_imp = re.search(
        r"\bIMPORTANCIA\b\s*(.*?)(?=\s*\b(?:IMPORTANCIA|MECANISMO|EVIDENCIAS|REFERENCIAS)\b|$)",
        cuerpo_limpio,
        re.IGNORECASE
    )
    if match_imp and match_imp.group(1).strip():
        texto_imp = match_imp.group(1).strip(" .:-")
        # Tomar las primeras 1-2 frases breves
        frases = re.split(r"(?<=[.!?])\s+", texto_imp)
        resumen = " ".join(frases[:2]).strip()
        if len(resumen) > 220:
            resumen = resumen[:217].rsplit(" ", 1)[0] + "..."
        return resumen

    # Si es contraindicación, precaución o reacción adversa, tomar la primera frase útil del cuerpo
    if cuerpo_limpio:
        texto_sin_viñetas = re.sub(r"^-\s*", "", cuerpo_limpio)
        frases = re.split(r"(?<=[.!?])\s+", texto_sin_viñetas)
        resumen = frases[0].strip() if frases else texto_sin_viñetas
        if len(resumen) > 220:
            resumen = resumen[:217].rsplit(" ", 1)[0] + "..."
        return resumen

    return f"Alerta de tipo {tipo.lower()} relacionada con: {motivo}."

def determinar_grado_alerta(tipo: str, motivo: str, cuerpo: str) -> str:
    """
    Asigna el grado orientativo: 'Importante', 'Media' o 'Sin importancia'.
    """
    m_low = motivo.lower()
    c_low = cuerpo.lower()

    if tipo == "Contraindicación":
        return "Importante"

    if tipo == "Reacción adversa":
        if any(p in c_low for p in ["grave", "anafilax", "hemorrag", "rabdomiólisis", "agranulocitosis"]):
            return "Importante"
        return "Sin importancia"

    if tipo == "Interacción":
        if any(p in m_low + " " + c_low for p in ["anticoagulant", "antitrombot", "hemorrag", "grave", "evitar"]):
            return "Importante"
        if any(p in c_low for p in ["sin significación", "poco significativo", "leve"]):
            return "Sin importancia"
        return "Media"

    if tipo == "Duplicidad":
        return "Media"

    # Precaución
    if any(p in m_low for p in ["cirugía", "cirugia", "embarazo", "insuficiencia renal grave", "insuficiencia hepática grave"]):
        return "Importante"

    return "Media"

def analizar_bloque(tipo: str, bloque_texto: str) -> dict:
    partes_corte = re.split(r"Crear incidencia|Alerta Revisada", bloque_texto, maxsplit=1, flags=re.IGNORECASE)
    zona_superior = partes_corte[0]
    zona_inferior = partes_corte[1] if len(partes_corte) > 1 else ""

    zona_superior = re.sub(
        r"^(?:INTERACCI[ÓO]N|CONTRAINDICACI[ÓO]N|PRECAUCI[ÓO]N|REACCI[ÓO]N\s+ADVERSA|DUPLICIDAD)\s*",
        "",
        zona_superior,
        count=1,
        flags=re.IGNORECASE
    ).strip()

    elementos = []
    for linea in zona_superior.split("\n"):
        if linea.strip():
            elementos.extend(separar_elementos_pegados(linea.strip()))

    if tipo in ["Interacción", "Duplicidad"]:
        farmacos = " + ".join(elementos) if elementos else "No especificado"
        if tipo == "Interacción":
            match_efecto = re.search(
                r"\bEFECTO\b\s*(.*?)\s*\bIMPORTANCIA\b",
                zona_inferior,
                re.IGNORECASE | re.DOTALL
            )
            if match_efecto and match_efecto.group(1).strip():
                motivo = re.sub(r"\s+", " ", match_efecto.group(1)).strip(" :-")
            else:
                motivo = "Interacción farmacológica"
        else:
            motivo = "Posible duplicidad terapéutica"
    else:
        if len(elementos) >= 2:
            motivo = elementos[-1]
            farmacos = " + ".join(elementos[:-1])
        elif len(elementos) ==
