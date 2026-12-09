
import streamlit as st
import re
import csv
import io
import unicodedata

# --------------------------------------------------
# CONFIGURACIÓN
# --------------------------------------------------

st.set_page_config(
    page_title="Analizador de alertas NODOFARMA",
    page_icon="💊",
    layout="wide"
)

# --------------------------------------------------
# CONTRASEÑA
# --------------------------------------------------

if "autenticado" not in st.session_state:
    st.session_state.autenticado = False

if not st.session_state.autenticado:
    st.title("Analizador de alertas NODOFARMA")
    password = st.text_input("Introduce la contraseña", type="password")

    if st.button("Entrar"):
        if password == st.secrets["APP_PASSWORD"]:
            st.session_state.autenticado = True
            st.rerun()
        else:
            st.error("Contraseña incorrecta.")

    st.stop()

# --------------------------------------------------
# TÍTULO
# --------------------------------------------------

st.title("💊 Analizador de alertas NODOFARMA")
st.write(
    "Pega el texto de las alertas de NODOFARMA para obtener "
    "una tabla organizada y facilitar su revisión farmacéutica."
)

st.info(
    "No introduzcas nombres, DNI, datos de contacto ni otros datos "
    "que permitan identificar a pacientes."
)

# --------------------------------------------------
# NORMALIZACIÓN
# --------------------------------------------------

def normalizar(texto):
    texto = str(texto or "").upper()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(
        c for c in texto if unicodedata.category(c) != "Mn"
    )
    return texto


# --------------------------------------------------
# MEDICAMENTOS Y MARCAS
# --------------------------------------------------

MEDICAMENTOS = {
    "CITALOPRAM": [
        "Citalopram"
    ],
    "APIXABAN": [
        "Apixaban", "Apixabán", "Eliquis"
    ],
    "METAMIZOL": [
        "Metamizol", "Nolotil"
    ],
    "FUROSEMIDA": [
        "Furosemida"
    ],
    "BISOPROLOL": [
        "Bisoprolol"
    ],
    "LINAGLIPTINA": [
        "Linagliptina", "Trajenta"
    ],
    "ALENDRONATO": [
        "Alendronato", "Ácido alendrónico"
    ],
    "CARBONATO DE CALCIO": [
        "Carbonato cálcico", "Carbonato de calcio"
    ],
    "PITAVASTATINA": [
        "Pitavastatina", "Alipza"
    ],
    "NITROGLICERINA": [
        "Nitroglicerina", "Nitrofix", "Minitran"
    ]
}


def detectar_medicamentos(texto):
    texto_norm = normalizar(texto)
    encontrados = []

    for principio, nombres in MEDICAMENTOS.items():
        for nombre in nombres:
            if normalizar(nombre) in texto_norm:
                encontrados.append(principio)
                break

    return list(dict.fromkeys(encontrados))


# --------------------------------------------------
# SEPARACIÓN DE ALERTAS
# --------------------------------------------------

def extraer_bloques(texto):
    """
    Cada alerta se separa únicamente cuando aparece un encabezado
    explícito de NODOFARMA en una línea independiente.

    No se separa por EFECTO, IMPORTANCIA, MECANISMO,
    REFERENCIAS, estudios ni por palabras del texto explicativo.
    """

    texto = texto.replace("\r\n", "\n").replace("\r", "\n")

    patron = re.compile(
        r"(?im)^[ \t]*"
        r"(INTERACCION|REACCION\s+ADVERSA|"
        r"CONTRAINDICACION|PRECAUCION|DUPLICIDAD)"
        r"[ \t]*$"
    )

    coincidencias = list(patron.finditer(texto))

    if not coincidencias:
        texto = texto.strip()
        return [texto] if texto else []

    bloques = []

    for i, coincidencia in enumerate(coincidencias):
        inicio = coincidencia.end()

        if i + 1 < len(coincidencias):
            final = coincidencias[i + 1].start()
        else:
            final = len(texto)

        bloque = texto[inicio:final].strip()

        if bloque:
            bloques.append(bloque)

    # Si solo hay un encabezado, todo el contenido pertenece
    # a esa misma alerta, incluidos estudios y bibliografía.
    return bloques


# --------------------------------------------------
# TIPO DE ALERTA
# --------------------------------------------------

def detectar_tipo(texto):
    t = normalizar(texto)

    if "REACCION ADVERSA" in t:
        return "Reacción adversa"

    if "CONTRAINDICACION" in t:
        return "Contraindicación"

    if "PRECAUCION" in t:
        return "Precaución"

    if "DUPLICIDAD" in t:
        return "Duplicidad"

    if "INTERACCION" in t or "EFECTO " in t:
        return "Interacción"

    return "No identificado"


# --------------------------------------------------
# MOTIVO
# --------------------------------------------------

def detectar_motivo(texto, tipo):
    lineas = texto.splitlines()
    t = normalizar(texto)

    if tipo == "Interacción":
        for linea in lineas:
            linea_limpia = linea.strip()

            if normalizar(linea_limpia).startswith("EFECTO"):
                return re.sub(
                    r"(?i)^EFECTO\s*",
                    "",
                    linea_limpia
                ).strip(" :.-")

        return "No identificado"

    if tipo == "Duplicidad":
        if "RIESGO DE SOBREDOSIS" in t:
            return "Riesgo de sobredosis"

        return "Duplicidad de tratamiento"

    if tipo == "Contraindicación":
        if "CIRUGIA" in t:
            return "Cirugía"
        return "Contraindicación indicada por NODOFARMA"

    if tipo == "Precaución":
        motivos = [
            "ANGINA DE PECHO",
            "CARDIOPATIA ISQUEMICA",
            "DIABETES",
            "DOLOR",
            "INSUFICIENCIA RENAL",
            "INSUFICIENCIA HEPATICA",
            "HIPOTENSION",
            "DESHIDRATACION"
        ]

        for motivo in motivos:
            if motivo in t:
                return motivo.title()

        return "Precaución indicada por NODOFARMA"

    if tipo == "Reacción adversa":
        if "DOLOR" in t:
            return "Dolor"
        return "Reacción adversa indicada por NODOFARMA"

    return "No identificado"


# --------------------------------------------------
# IMPORTANCIA ORIGINAL
# --------------------------------------------------

def extraer_importancia(texto):
    t = normalizar(texto)

    coincidencia = re.search(
        r"IMPORTANCIA\s*[:\-]?\s*(.*?)(?="
        r"\n\s*(?:MECANISMO|REFERENCIAS|BIBLIOGRAFIA)\b"
        r"|$)",
        texto,
        flags=re.IGNORECASE | re.DOTALL
    )

    if coincidencia:
        resultado = coincidencia.group(1).strip()
        resultado = re.sub(r"\s+", " ", resultado)
        return resultado[:1200]

    return ""


# --------------------------------------------------
# CLASIFICACIÓN ORIENTATIVA
# --------------------------------------------------

def clasificar_importancia(texto, tipo):
    t = normalizar(texto)

    if tipo == "Contraindicación":
        return "Alta (orientativa)"

    if tipo == "Duplicidad" and "SOBREDOSIS" in t:
        return "Alta (orientativa)"

    if tipo in [
        "Interacción",
        "Precaución",
        "Reacción adversa"
    ]:
        return "Media (orientativa)"

    if tipo == "Duplicidad":
        return "Media (orientativa)"

    return "No clasificada"


# --------------------------------------------------
# RESUMEN
# --------------------------------------------------

def extraer_resumen(texto, tipo, motivo):
    t = normalizar(texto)
    motivo_norm = normalizar(motivo)

    if tipo == "Interacción":

        if "HEMORRAG" in t:
            return (
                "La asociación puede aumentar el riesgo de hemorragia. "
                "Se recomienda precaución y vigilancia clínica ante "
                "posibles signos de sangrado."
            )

        if "HIPOGLUCEM" in t and "BETABLOQUE" in t:
            return (
                "La asociación puede aumentar el riesgo de hipoglucemia. "
                "Los betabloqueantes pueden enmascarar algunos de sus "
                "síntomas, como las palpitaciones o el temblor."
            )

        if "HIPOGLUCEM" in t:
            return (
                "La alerta señala una posible alteración del control "
                "glucémico y riesgo de hipoglucemia."
            )

        if (
            "DIURETICO" in t
            and (
                "AINE" in t
                or "METAMIZOL" in t
            )
        ):
            return (
                "La asociación puede reducir el efecto diurético y "
                "antihipertensivo y afectar a la función renal."
            )

        if "BISFOSFONATO" in t or "ABSORCION" in t:
            return (
                "La administración conjunta puede reducir la absorción "
                "del bisfosfonato y disminuir su actividad terapéutica."
            )

        importancia = extraer_importancia(texto)

        if importancia:
            frases = re.split(r"(?<=[.!?])\s+", importancia)
            resumen = " ".join(frases[:2]).strip()
            return resumen[:450]

        return (
            "NODOFARMA señala una posible interacción entre los "
            "medicamentos indicados. Es necesario revisar la información "
            "original y valorar su relevancia clínica."
        )

    if tipo == "Duplicidad":
        if "SOBREDOSIS" in t:
            return (
                "La duplicidad puede provocar una dosis total excesiva "
                "del medicamento y aumentar el riesgo de sobredosis."
            )

        return (
            "NODOFARMA señala una posible duplicidad de tratamiento. "
            "Conviene comprobar las pautas y dosis prescritas."
        )

    if tipo == "Contraindicación":
        return (
            "NODOFARMA señala una contraindicación relacionada con "
            + motivo
            + ". Es necesario comprobar si esta circunstancia está "
            "presente en el paciente."
        )

    if tipo == "Precaución":
        return (
            "La alerta señala una precaución de uso relacionada con "
            + motivo
            + ". Conviene comprobar esta circunstancia y valorar "
            "la situación clínica."
        )

    if tipo == "Reacción adversa":
        if motivo_norm == "DOLOR":
            return (
                "La ficha del medicamento recoge el dolor "
                "musculoesquelético como posible reacción adversa. "
                "La alerta no confirma que se haya producido en el paciente."
            )

        return (
            "La información del medicamento recoge posibles reacciones "
            "adversas. La alerta no confirma que se hayan producido "
            "en el paciente."
        )

    return "Revisar el motivo y la información de la alerta original."


# --------------------------------------------------
# ANÁLISIS DE UNA ALERTA
# --------------------------------------------------

def analizar_alerta(texto):
    tipo = detectar_tipo(texto)
    medicamentos = detectar_medicamentos(texto)
    motivo = detectar_motivo(texto, tipo)
    importancia = clasificar_importancia(texto, tipo)
    resumen = extraer_resumen(texto, tipo, motivo)

    if len(medicamentos) >= 2:
        farmacos = " + ".join(medicamentos)
    elif len(medicamentos) == 1:
        farmacos = medicamentos[0]
    else:
        farmacos = "No identificados"

    return {
        "Tipo": tipo,
        "Fármacos implicados": farmacos,
        "Motivo": motivo,
        "Importancia": importancia,
        "Resumen": resumen,
        "Nº alertas": 1
    }


# --------------------------------------------------
# ENTRADA DE TEXTO
# --------------------------------------------------

texto_usuario = st.text_area(
    "Pega aquí el texto de NODOFARMA:",
    height=300,
    placeholder="Pega aquí una o varias alertas..."
)

# --------------------------------------------------
# BOTÓN DE ANÁLISIS
# --------------------------------------------------

if st.button("Analizar alertas", type="primary"):

    if not texto_usuario.strip():
        st.warning("Primero debes pegar el texto de las alertas.")

    else:
        bloques = extraer_bloques(texto_usuario)

        resultados = []

        for bloque in bloques:
            resultados.append(analizar_alerta(bloque))

        if resultados:
            st.success(
                f"Se han identificado {len(resultados)} alerta(s)."
            )

            st.subheader("Resultado del análisis")

            st.dataframe(
                resultados,
                use_container_width=True,
                hide_index=True,
                height=600,
                row_height=120,
                column_config={
                    "Tipo": st.column_config.TextColumn(
                        "Tipo",
                        width="small"
                    ),
                    "Fármacos implicados": st.column_config.TextColumn(
                        "Fármacos implicados",
                        width="medium"
                    ),
                    "Motivo": st.column_config.TextColumn(
                        "Motivo",
                        width="large"
                    ),
                    "Importancia": st.column_config.TextColumn(
                        "Importancia",
                        width="medium"
                    ),
                    "Resumen": st.column_config.TextColumn(
                        "Resumen",
                        width="large"
                    ),
                    "Nº alertas": st.column_config.NumberColumn(
                        "Nº alertas",
                        width="small"
                    )
                }
            )

            # --------------------------------------
            # DESCARGA CSV
            # --------------------------------------

            salida = io.StringIO()

            escritor = csv.DictWriter(
                salida,
                fieldnames=[
                    "Tipo",
                    "Fármacos implicados",
                    "Motivo",
                    "Importancia",
                    "Resumen",
                    "Nº alertas"
                ],
                delimiter=";"
            )

            escritor.writeheader()
            escritor.writerows(resultados)

            st.download_button(
                "Descargar tabla en CSV",
                data=salida.getvalue().encode("utf-8-sig"),
                file_name="analisis_alertas_nodofarma.csv",
                mime="text/csv"
            )

        else:
            st.warning("No se han podido identificar alertas.")

# --------------------------------------------------
# AVISO FINAL
# --------------------------------------------------

st.divider()

st.caption(
    "La clasificación de importancia es orientativa y no corresponde "
    "a una clasificación oficial de NODOFARMA. Los resultados deben "
    "ser revisados y validados por el farmacéutico. Esta herramienta "
    "facilita la organización de la información, pero no sustituye "
    "el criterio profesional."
)
