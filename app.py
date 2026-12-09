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
        table-layout: auto;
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
        overflow-wrap: anywhere;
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

def limpiar_ruido_interfaz(texto: str) -> str:
    limpio = re.sub(r"Crear\s+incidencia", " ", texto, flags=re.IGNORECASE)
    limpio = re.sub(r"Alerta\s+Revisada", " ", limpio, flags=re.IGNORECASE)
    limpio = re.sub(r"\s+", " ", limpio).strip()
    return limpio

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
    elementos = []
    for parte in marcada.split("|||"):
        limpia = limpiar_ruido_interfaz(parte).strip(" -•\t\n")
        if limpia:
            elementos.append(limpia)
    return elementos

def condensar_frase_clave(texto: str, max_chars: int = 125) -> str:
    """Resume una frase larga quedándose con la idea principal y acortando sin cortar palabras."""
    limpio = limpiar_ruido_interfaz(texto).strip(" .:-")
    if not limpio:
        return ""
    # Tomar solo la primera oración si hay varias
    primera_oracion = re.split(r"(?<=[.!?])\s+", limpio)[0].strip(" .")
    # Quitar coletillas iniciales largas de relleno si existen
    primera_oracion = re.sub(
        r"^(?:En\s+t[ée]rminos\s+generales,?\s*|Se\s+ha\s+observado\s+que\s*|La\s+interacci[óo]n\s+ha\s+sido\s+descrita[^,]*,\s*)",
        "",
        primera_oracion,
        flags=re.IGNORECASE
    ).strip(" .")
    if not primera_oracion:
        primera_oracion = limpio

    if len(primera_oracion) <= max_chars:
        return primera_oracion.capitalize() + "."

    cortado = primera_oracion[:max_chars].rsplit(" ", 1)[0].rstrip(",;:- ")
    return (cortado if cortado else primera_oracion[:max_chars]).capitalize() + "..."

def extraer_resumen_del_texto(tipo: str, motivo: str, cuerpo: str) -> str:
    """
    Extrae solo la idea clave del texto de NODOFARMA de forma breve.
    """
    cuerpo_limpio = limpiar_ruido_interfaz(cuerpo)

    # Buscar el bloque IMPORTANCIA en interacciones
    match_imp = re.search(
        r"\bIMPORTANCIA\b\s*(.*?)(?=\s*\b(?:IMPORTANCIA|MECANISMO|EVIDENCIAS|REFERENCIAS)\b|$)",
        cuerpo_limpio,
        re.IGNORECASE
    )
    if match_imp and match_imp.group(1).strip():
        return condensar_frase_clave(match_imp.group(1), max_chars=130)

    # Si el motivo aparece mencionado dentro del cuerpo, intentar extraer la frase clave ligada a ese motivo
    if motivo and len(motivo) > 2:
        patron_motivo = re.compile(
            r"[^.!?]*\b" + re.escape(motivo.split()[0]) + r"\b[^.!?]*[.!?]?",
            re.IGNORECASE
        )
        m_frase = patron_motivo.search(cuerpo_limpio)
        if m_frase and m_frase.group(0).strip():
            return condensar_frase_clave(m_frase.group(0), max_chars=130)

    if cuerpo_limpio:
        texto_sin_viñetas = re.sub(r"^\s*-\s*", "", cuerpo_limpio)
        return condensar_frase_clave(texto_sin_viñetas, max_chars=130)

    return f"Clave: {motivo}."

def determinar_grado_alerta(tipo: str, motivo: str, cuerpo: str) -> str:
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

    if any(p in m_low for p in ["cirugía", "cirugia", "embarazo", "insuficiencia renal grave", "insuficiencia hepática grave"]):
        return "Importante"

    return "Media"

def analizar_bloque(tipo: str, bloque_texto: str) -> dict:
    partes_corte = re.split(r"Crear\s+incidencia|Alerta\s+Revisada", bloque_texto, maxsplit=1, flags=re.IGNORECASE)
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
                motivo = limpiar_ruido_interfaz(match_efecto.group(1)).strip(" :-")
            else:
                motivo = "Interacción farmacológica"
        else:
            motivo = "Posible duplicidad terapéutica"
    else:
        if len(elementos) >= 2:
            motivo = elementos[-1]
            farmacos = " + ".join(elementos[:-1])
        elif len(elementos) == 1:
            farmacos = elementos[0]
            motivo = "Revisar detalle de la alerta"
        else:
            farmacos = "No especificado"
            motivo = "No especificado"

    motivo_limpio = limpiar_ruido_interfaz(motivo)
    motivo_formateado = motivo_limpio.capitalize() if motivo_limpio.isupper() else motivo_limpio
    grado = determinar_grado_alerta(tipo, motivo_formateado, zona_inferior)
    resumen = extraer_resumen_del_texto(tipo, motivo_formateado, zona_inferior)

    return {
        "Tipo de alerta": tipo,
        "Fármacos implicados": limpiar_ruido_interfaz(farmacos),
        "Motivo": motivo_formateado,
        "Grado": grado,
        "Resumen del motivo": resumen,
        "Nº alertas": 1
    }

# ==========================================
# 4. INTERFAZ DE USUARIO PRINCIPAL
# ==========================================
st.title("💊 Analizador de Alertas NODOFARMA")
st.markdown("Pega directamente las alertas copiadas desde **NODOFARMA Asistencial** para generar una tabla de revisión farmacéutica.")

texto_usuario = st.text_area(
    "Pega aquí el texto de las alertas:",
    height=220,
    placeholder="Pega aquí una o varias alertas copiadas directamente de NODOFARMA..."
)

if st.button("Analizar alertas", type="primary"):
    if not texto_usuario.strip():
        st.warning("Por favor, pega el texto de al menos una alerta antes de analizar.")
    else:
        bloques = extraer_bloques(texto_usuario)

        if not bloques:
            st.error(
                "No se han podido separar las alertas. Revisa que el texto pegado incluya "
                "los encabezados de NODOFARMA (INTERACCIÓN, CONTRAINDICACIÓN, PRECAUCIÓN, REACCIÓN ADVERSA o DUPLICIDAD)."
            )
        else:
            resultados = [analizar_bloque(tipo, b_texto) for tipo, b_texto in bloques]
            df = pd.DataFrame(resultados)

            st.success(f"Alertas generadas: **{len(df)}**")

            st.markdown("""
            <div class="leyenda-container">
                <strong>Leyenda de colores:</strong>
                <span><span class="caja-color" style="background-color: #FADBD8;"></span>Alerta importante</span>
                <span><span class="caja-color" style="background-color: #FCF3CF;"></span>Alerta media</span>
                <span><span class="caja-color" style="background-color: #D4EFDF;"></span>Alerta sin importancia</span>
            </div>
            """, unsafe_allow_html=True)

            filas_html = []
            for _, row in df.iterrows():
                grado_val = str(row["Grado"]).lower()
                if "importante" in grado_val and "sin" not in grado_val:
                    clase_fila = "fila-importante"
                elif "sin importancia" in grado_val:
                    clase_fila = "fila-sin-importancia"
                else:
                    clase_fila = "fila-media"

                celdas = "".join(
                    f"<td>{html.escape(str(row[col]))}</td>"
                    for col in df.columns
                )
                filas_html.append(f'<tr class="{clase_fila}">{celdas}</tr>')

            cabeceras_html = "".join(f"<th>{html.escape(col)}</th>" for col in df.columns)
            tabla_completa = f"""
            <table class="tabla-nodofarma">
                <thead>
                    <tr>{cabeceras_html}</tr>
                </thead>
                <tbody>
                    {''.join(filas_html)}
                </tbody>
            </table>
            """
            st.markdown(tabla_completa, unsafe_allow_html=True)

            csv_data = df.to_csv(index=False, sep=";").encode("utf-8-sig")
            st.download_button(
                label="📥 Descargar tabla en CSV",
                data=csv_data,
                file_name="alertas_nodofarma.csv",
                mime="text/csv"
            )
