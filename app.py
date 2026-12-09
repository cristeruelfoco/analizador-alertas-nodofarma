
import streamlit as st
import pandas as pd
import re
import csv
import io
import unicodedata


# =========================================================
# CONFIGURACIÓN
# =========================================================

st.set_page_config(
    page_title="Analizador de alertas NODOFARMA",
    page_icon="💊",
    layout="wide"
)

st.title("💊 Analizador de alertas NODOFARMA")
st.write(
    "Pega las alertas copiadas de NODOFARMA para organizarlas "
    "en una tabla y facilitar su revisión farmacéutica."
)


# =========================================================
# ACCESO CON CONTRASEÑA
# =========================================================

if "autenticado" not in st.session_state:
    st.session_state.autenticado = False

if not st.session_state.autenticado:
    st.subheader("Acceso a la herramienta")

    password = st.text_input(
        "Introduce la contraseña",
        type="password"
    )

    if st.button("Entrar"):
        try:
            if password == st.secrets["APP_PASSWORD"]:
                st.session_state.autenticado = True
                st.rerun()
            else:
                st.error("Contraseña incorrecta.")
        except Exception:
            st.error("No se ha podido comprobar la contraseña.")

    st.stop()


# =========================================================
# MEDICAMENTOS Y ALIAS
# =========================================================

MEDICAMENTOS = {
    "Citalopram": [
        "citalopram", "citalopram combix"
    ],
    "Apixaban": [
        "apixaban", "eliquis"
    ],
    "Metamizol": [
        "metamizol", "nolotil", "metamizol alter"
    ],
    "Furosemida": [
        "furosemida", "seguril"
    ],
    "Bisoprolol": [
        "bisoprolol"
    ],
    "Linagliptina": [
        "linagliptina", "trajenta"
    ],
    "Ácido alendrónico": [
        "acido alendronico",
        "alendronico acido",
        "alendronato",
        "acido alendronico semanal almus",
        "alendronico semanal almus"
    ],
    "Carbonato cálcico": [
        "natecal d flas",
        "natecal d",
        "calcio carbonato",
        "carbonato calcico",
        "carbonato de calcio"
    ],
    "Pitavastatina": [
        "pitavastatina", "alipza"
    ],
    "Nitroglicerina": [
        "nitroglicerina", "nitrofix", "minitran"
    ],
    "Ibuprofeno": [
        "ibuprofeno"
    ],
    "Naproxeno": [
        "naproxeno"
    ],
    "Omeprazol": [
        "omeprazol"
    ],
    "Metformina": [
        "metformina"
    ],
    "Insulina": [
        "insulina"
    ],
    "Amlodipino": [
        "amlodipino"
    ],
    "Losartán": [
        "losartan"
    ],
    "Enalapril": [
        "enalapril"
    ],
    "Sintrom": [
        "sintrom", "acenocumarol"
    ],
    "Ácido acetilsalicílico": [
        "acido acetilsalicilico", "aas", "aspirina"
    ]
}


# =========================================================
# FUNCIONES GENERALES
# =========================================================

def normalizar(texto):
    texto = str(texto).lower()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(
        c for c in texto
        if unicodedata.category(c) != "Mn"
    )
    return texto


def limpiar_texto(texto):
    texto = re.sub(r"\[image\]\(.*?\)", " ", texto)
    texto = re.sub(r"\[.*?\]\(.*?\)", " ", texto)
    texto = re.sub(r"\*\*", "", texto)
    texto = re.sub(r"\\-", "-", texto)
    texto = re.sub(r"\s+", " ", texto)
    return texto.strip()


# =========================================================
# DETECCIÓN DE MEDICAMENTOS
# =========================================================

def detectar_medicamentos(texto):
    texto_normalizado = normalizar(texto)

    encontrados = []

    for principio, alias_lista in MEDICAMENTOS.items():
        coincidencias = []

        for alias in alias_lista:
            alias_normalizado = normalizar(alias)

            patron = r"(?<![a-z0-9])" + re.escape(alias_normalizado) + r"(?![a-z0-9])"

            if re.search(patron, texto_normalizado):
                coincidencias.append(alias)

        if coincidencias:
            alias_elegido = max(coincidencias, key=len)

            if principio == "Carbonato cálcico" and "flas" in normalizar(alias_elegido):
                nombre = "Natecal D Flas"
            elif principio == "Carbonato cálcico":
                nombre = "Natecal D"
            elif principio == "Ácido alendrónico" and "almus" in normalizar(alias_elegido):
                nombre = "Ácido alendrónico Almus"
            elif principio == "Pitavastatina" and "alipza" in normalizar(alias_elegido):
                nombre = "Alipza (pitavastatina)"
            elif principio == "Linagliptina" and "trajenta" in normalizar(alias_elegido):
                nombre = "Trajenta (linagliptina)"
            elif principio == "Nitroglicerina" and "nitrofix" in normalizar(alias_elegido):
                nombre = "Nitrofix"
            elif principio == "Nitroglicerina" and "minitran" in normalizar(alias_elegido):
                nombre = "Minitran"
            else:
                nombre = principio

            encontrados.append(nombre)

    return list(dict.fromkeys(encontrados))


# =========================================================
# DETECCIÓN DEL TIPO DE ALERTA
# =========================================================

TIPOS_ALERTA = [
    "CONTRAINDICACIÓN",
    "INTERACCIÓN",
    "PRECAUCIÓN",
    "REACCIÓN ADVERSA",
    "DUPLICIDAD"
]


def detectar_tipo(texto):
    texto_normalizado = normalizar(texto)

    for tipo in TIPOS_ALERTA:
        if normalizar(tipo) in texto_normalizado:
            return tipo.capitalize()

    return "Otra"


# =========================================================
# SEPARACIÓN DE ALERTAS
# =========================================================

def extraer_bloques(texto):
    texto = texto.replace("\r", "\n")

    patron = (
        r"(?=(?:\[image\]\(.*?\))?\s*"
        r"(?:CONTRAINDICACI[ÓO]N|INTERACCI[ÓO]N|"
        r"PRECAUCI[ÓO]N|REACCI[ÓO]N\s+ADVERSA|DUPLICIDAD))"
    )

    partes = re.split(patron, texto, flags=re.IGNORECASE)

    bloques = []

    for parte in partes:
        parte = parte.strip()

        if not parte:
            continue

        tipo = detectar_tipo(parte)

        if tipo != "Otra" and "Crear incidencia" in parte:
            bloques.append(parte)

    if not bloques and "Crear incidencia" in texto:
        bloques = [texto]

    return bloques


# =========================================================
# DETECCIÓN DEL MOTIVO
# =========================================================

MOTIVOS = [
    "CARDIOPATIA ISQUEMICA",
    "ANGINA DE PECHO",
    "INSUFICIENCIA RENAL",
    "INSUFICIENCIA HEPATICA",
    "DIABETES",
    "CIRUGIA",
    "DOLOR",
    "SEPSIS",
    "HIPOTENSION",
    "TRAUMATISMO",
    "CONVULSIONES",
    "EMBARAZO",
    "LACTANCIA",
    "ASMA",
    "ULCERA",
    "HIPERTENSION"
]


def detectar_motivo(bloque):
    # El motivo se busca en la cabecera, antes de "Crear incidencia".
    cabecera = bloque.split("Crear incidencia")[0]
    cabecera_normalizada = normalizar(cabecera)

    coincidencias = []

    for motivo in MOTIVOS:
        motivo_normalizado = normalizar(motivo)

        patron = r"(?<![a-z0-9])" + re.escape(motivo_normalizado) + r"(?![a-z0-9])"

        for coincidencia in re.finditer(patron, cabecera_normalizada):
            coincidencias.append(
                (coincidencia.start(), motivo)
            )

    if coincidencias:
        coincidencias.sort(key=lambda x: x[0])
        motivo = coincidencias[-1][1]
        return motivo.capitalize()

    # En interacciones, el mecanismo puede aparecer en el cuerpo.
    if detectar_tipo(bloque) == "Interacción":
        cuerpo = bloque.split("Alerta Revisada")[-1]

        match = re.search(
            r"(EFECTO[^.\n]*|AUMENTO[^.\n]*|DISMINUCIÓN[^.\n]*)",
            limpiar_texto(cuerpo),
            flags=re.IGNORECASE
        )

        if match:
            return match.group(1).strip().capitalize()

    return "No identificado"


# =========================================================
# RESÚMENES DE LAS ALERTAS
# =========================================================

def extraer_resumen(bloque, tipo, medicamentos, motivo):
    texto = normalizar(bloque)
    meds = normalizar(" ".join(medicamentos))

    # INTERACCIONES

    if tipo == "Interacción":

        if (
            "carbonato calcico" in meds
            and "alendronico" in meds
        ):
            return (
                "El calcio puede reducir la absorción del ácido "
                "alendrónico y disminuir su efecto terapéutico. "
                "Conviene separar las tomas."
            )

        if "citalopram" in meds and "apixaban" in meds:
            return (
                "La combinación puede aumentar el riesgo de sangrado. "
                "Conviene valorar y vigilar posibles signos hemorrágicos."
            )

        if "metamizol" in meds and "furosemida" in meds:
            return (
                "La combinación puede reducir el efecto diurético "
                "y afectar a la función renal."
            )

        if "bisoprolol" in meds and "linagliptina" in meds:
            return (
                "El betabloqueante puede enmascarar algunos síntomas "
                "de hipoglucemia."
            )

        if "furosemida" in meds and "linagliptina" in meds:
            return (
                "Revisar la interacción descrita y valorar su "
                "relevancia según la situación del paciente."
            )

        return (
            "Existe una interacción descrita entre los medicamentos "
            "implicados. Revisar su relevancia clínica."
        )

    # CONTRAINDICACIONES

    if tipo == "Contraindicación":

        if "pitavastatina" in meds and "cirugia" in texto:
            return (
                "Se desaconseja el uso de pitavastatina en cirugía "
                "mayor por el riesgo de miopatía y rabdomiólisis."
            )

        return (
            "La alerta señala una posible contraindicación para "
            "la combinación o situación descrita. Requiere revisión."
        )

    # PRECAUCIONES

    if tipo == "Precaución":

        if "metamizol" in meds and "angina de pecho" in normalizar(motivo):
            return (
                "En pacientes con angina de pecho debe tenerse en "
                "cuenta el riesgo de hipotensión asociado al metamizol."
            )

        if "metamizol" in meds and "cardiopatia isquemica" in normalizar(motivo):
            return (
                "El metamizol puede producir hipotensión. Se recomienda "
                "tener precaución en pacientes con cardiopatía isquémica."
            )

        if "pitavastatina" in meds and "dolor" in normalizar(motivo):
            return (
                "La alerta advierte del riesgo de lesión muscular "
                "y rabdomiólisis asociado a pitavastatina."
            )

        if "linagliptina" in meds and "diabetes" in normalizar(motivo):
            if "tipo 1" in texto or "diabetes mellitus tipo i" in texto:
                return (
                    "La linagliptina no está indicada para el tratamiento "
                    "de la diabetes mellitus tipo 1."
                )

        if "insuficiencia renal" in texto:
            return (
                "La alerta recoge precauciones de uso en pacientes "
                "con insuficiencia renal. Revisar la función renal."
            )

        if "hipotension" in texto:
            return (
                "La alerta advierte del posible riesgo de hipotensión. "
                "Valorar la situación clínica y la presión arterial."
            )

        if "rabdomiolisis" in texto or "miopatia" in texto:
            return (
                "La alerta advierte del posible riesgo de miopatía "
                "o rabdomiólisis."
            )

        if "insuficiencia hepatica" in texto:
            return (
                "La alerta recoge precauciones de uso en pacientes "
                "con insuficiencia hepática."
            )

        return (
            "La alerta recoge una precaución de uso en la situación "
            "indicada. Revisar el texto original."
        )

    # REACCIONES ADVERSAS

    if tipo == "Reacción adversa":
        return (
            "La alerta recoge una posible reacción adversa asociada "
            "al medicamento. No implica que se haya producido en el paciente."
        )

    # DUPLICIDADES

    if tipo == "Duplicidad":
        return (
            "Se detecta una posible duplicidad de tratamiento. "
            "Comprobar principios activos, dosis y pautas."
        )

    return (
        "Revisar el contenido de la alerta original para valorar "
        "su significado."
    )


# =========================================================
# CLASIFICACIÓN ORIENTATIVA DE IMPORTANCIA
# =========================================================

def clasificar_importancia(tipo, bloque):
    texto = normalizar(bloque)

    if tipo == "Contraindicación":
        return "Alta"

    if tipo == "Duplicidad":
        if any(
            palabra in texto
            for palabra in [
                "sobredosis",
                "dosis maxima",
                "superior a la dosis",
                "toxicidad"
            ]
        ):
            return "Alta"

        return "Media"

    if tipo in [
        "Interacción",
        "Precaución",
        "Reacción adversa"
    ]:
        return "Media"

    return "Baja"


# =========================================================
# ANÁLISIS DE UNA ALERTA
# =========================================================

def analizar_alerta(bloque):
    tipo = detectar_tipo(bloque)
    medicamentos = detectar_medicamentos(bloque)
    motivo = detectar_motivo(bloque)

    importancia = clasificar_importancia(tipo, bloque)

    resumen = extraer_resumen(
        bloque,
        tipo,
        medicamentos,
        motivo
    )

    return {
        "Tipo": tipo,
        "Fármacos implicados": " + ".join(medicamentos)
        if medicamentos else "No identificados",
        "Motivo": motivo,
        "Importancia": importancia,
        "Resumen": resumen,
        "Nº alertas": 1
    }


# =========================================================
# COLORES DE LA TABLA
# =========================================================

def colorear_fila(fila):
    importancia = fila["Importancia"]

    if importancia == "Alta":
        color = "background-color: #FCE4EC"
    elif importancia == "Media":
        color = "background-color: #FFF4CC"
    else:
        color = "background-color: #E2F0D9"

    return [color] * len(fila)


# =========================================================
# INTERFAZ PRINCIPAL
# =========================================================

st.subheader("Introducir alertas")

texto_alertas = st.text_area(
    "Pega aquí todas las alertas copiadas de NODOFARMA:",
    height=300,
    placeholder="Pega aquí el texto de las alertas..."
)

if st.button("Analizar alertas", type="primary"):

    if not texto_alertas.strip():
        st.warning("Primero debes pegar alguna alerta.")

    else:
        bloques = extraer_bloques(texto_alertas)

        if not bloques:
            st.warning(
                "No se han detectado alertas. Comprueba que has "
                "copiado el texto completo de NODOFARMA."
            )

        else:
            resultados = []

            for bloque in bloques:
                resultados.append(
                    analizar_alerta(bloque)
                )

            df = pd.DataFrame(resultados)

            st.session_state["resultado_analisis"] = df


# =========================================================
# RESULTADOS
# =========================================================

if "resultado_analisis" in st.session_state:

    df = st.session_state["resultado_analisis"]

    st.divider()
    st.subheader("Resultado del análisis")

    st.markdown(
        """
        **Leyenda de importancia:**

        🩷 Rosa pastel: Importancia alta

        🟨 Amarillo pastel: Importancia media

        🟩 Verde pastel: Importancia baja
        """
    )

    st.caption(
        "La importancia es una clasificación orientativa generada "
        "por reglas automáticas. No representa la gravedad oficial "
        "de NODOFARMA ni sustituye la valoración del farmacéutico."
    )

    st.dataframe(
    df.style.apply(colorear_fila, axis=1),
    use_container_width=True,
    hide_index=True,
    height=700,
    row_height=150,
    column_config={
        "Tipo": st.column_config.TextColumn("Tipo", width="small"),
        "Fármacos implicados": st.column_config.TextColumn(
            "Fármacos implicados", width="medium"
        ),
        "Motivo": st.column_config.TextColumn("Motivo", width="medium"),
        "Importancia": st.column_config.TextColumn(
            "Importancia", width="small"
        ),
        "Resumen": st.column_config.TextColumn(
            "Resumen", width="large"
        ),
        "Nº alertas": st.column_config.NumberColumn(
            "Nº alertas", width="small"
        )
    }
)
    )

    st.write(
        f"**Total de alertas detectadas: {len(df)}**"
    )

    # DESCARGA CSV

    salida = io.StringIO()

    df.to_csv(
        salida,
        index=False,
        sep=";",
        encoding="utf-8-sig"
    )

    st.download_button(
        label="📥 Descargar resultados en CSV",
        data=salida.getvalue().encode("utf-8-sig"),
        file_name="analisis_alertas_nodofarma.csv",
        mime="text/csv"
    )

    st.divider()

    st.warning(
        "Esta herramienta organiza y resume la información de las "
        "alertas. No realiza una validación clínica ni sustituye "
        "la revisión del farmacéutico. Comprueba siempre el texto "
        "original de NODOFARMA antes de tomar decisiones."
    )
