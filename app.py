
import streamlit as st
import pandas as pd
import re
import io
import unicodedata
import html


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
        "citalopram",
        "citalopram combix"
    ],
    "Apixaban": [
        "apixaban",
        "eliquis"
    ],
    "Metamizol": [
        "metamizol",
        "nolotil",
        "metamizol alter"
    ],
    "Furosemida": [
        "furosemida",
        "seguril",
        "furosemida aurovitas"
    ],
    "Bisoprolol": [
        "bisoprolol",
        "bisoprolol aurovitas"
    ],
    "Linagliptina": [
        "linagliptina",
        "trajenta"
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
        "pitavastatina",
        "alipza"
    ],
    "Nitroglicerina": [
        "nitroglicerina",
        "nitrofix",
        "minitran"
    ],
    "Ibuprofeno": ["ibuprofeno"],
    "Naproxeno": ["naproxeno"],
    "Omeprazol": ["omeprazol"],
    "Metformina": ["metformina"],
    "Insulina": ["insulina"],
    "Amlodipino": ["amlodipino"],
    "Losartán": ["losartan"],
    "Enalapril": ["enalapril"],
    "Sintrom": ["sintrom", "acenocumarol"],
    "Ácido acetilsalicílico": [
        "acido acetilsalicilico",
        "aas",
        "aspirina"
    ]
}


# =========================================================
# FUNCIONES GENERALES
# =========================================================

def normalizar(texto):
    texto = str(texto).lower()
    texto = unicodedata.normalize("NFD", texto)
    return "".join(
        c for c in texto
        if unicodedata.category(c) != "Mn"
    )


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
    # Buscar primero en la cabecera comercial.
    cabecera = texto.split("Crear incidencia")[0]

    # Buscar también en el apartado de principios activos
    # situado después de "Alerta Revisada".
    if "Alerta Revisada" in texto:
        cuerpo = texto.split("Alerta Revisada", 1)[1]

        # Limitar la búsqueda a la zona anterior a la descripción
        # extensa de la interacción.
        cuerpo = re.split(
            r"\bEFECTO\b|\bIMPORTANCIA\b",
            cuerpo,
            maxsplit=1,
            flags=re.IGNORECASE
        )[0]

        texto_busqueda = cabecera + " " + cuerpo
    else:
        texto_busqueda = cabecera

    texto_normalizado = normalizar(texto_busqueda)
    cabecera_normalizada = normalizar(cabecera)

    encontrados = []

    for principio, alias_lista in MEDICAMENTOS.items():
        coincidencias_cabecera = []
        coincidencias_genericas = []

        for alias in alias_lista:
            alias_normalizado = normalizar(alias)

            patron = (
                r"(?<![a-z0-9])"
                + re.escape(alias_normalizado)
                + r"(?![a-z0-9])"
            )

            if re.search(patron, cabecera_normalizada):
                coincidencias_cabecera.append(alias)

            elif re.search(patron, texto_normalizado):
                coincidencias_genericas.append(alias)

        coincidencias = coincidencias_cabecera or coincidencias_genericas

        if coincidencias:
            alias_elegido = max(coincidencias, key=len)
            alias_normalizado = normalizar(alias_elegido)

            if principio == "Citalopram" and "combix" in alias_normalizado:
                nombre = "Citalopram Combix"
            elif principio == "Apixaban" and "eliquis" in alias_normalizado:
                nombre = "Eliquis (apixabán)"
            elif principio == "Metamizol" and "alter" in alias_normalizado:
                nombre = "Metamizol Alter"
            elif principio == "Carbonato cálcico":
                nombre = "Natecal D Flas" if "flas" in alias_normalizado else "Natecal D"
            elif principio == "Ácido alendrónico":
                nombre = "Ácido alendrónico Almus" if "almus" in alias_normalizado else "Ácido alendrónico"
            elif principio == "Pitavastatina" and "alipza" in alias_normalizado:
                nombre = "Alipza (pitavastatina)"
            elif principio == "Linagliptina" and "trajenta" in alias_normalizado:
                nombre = "Trajenta (linagliptina)"
            elif principio == "Nitroglicerina" and "nitrofix" in alias_normalizado:
                nombre = "Nitrofix"
            elif principio == "Nitroglicerina" and "minitran" in alias_normalizado:
                nombre = "Minitran"
            else:
                nombre = principio

            encontrados.append(nombre)

    return list(dict.fromkeys(encontrados))


    encontrados = []

    for principio, alias_lista in MEDICAMENTOS.items():
        coincidencias = []

        for alias in alias_lista:
            alias_normalizado = normalizar(alias)

            patron = (
                r"(?<![a-z0-9])"
                + re.escape(alias_normalizado)
                + r"(?![a-z0-9])"
            )

            if re.search(patron, texto_normalizado):
                coincidencias.append(alias)

        if coincidencias:
            alias_elegido = max(coincidencias, key=len)
            alias_normalizado = normalizar(alias_elegido)

            if principio == "Citalopram" and "combix" in alias_normalizado:
                nombre = "Citalopram Combix"

            elif principio == "Apixaban" and "eliquis" in alias_normalizado:
                nombre = "Eliquis (apixabán)"

            elif principio == "Metamizol" and "alter" in alias_normalizado:
                nombre = "Metamizol Alter"

            elif principio == "Carbonato cálcico":
                nombre = (
                    "Natecal D Flas"
                    if "flas" in alias_normalizado
                    else "Natecal D"
                )

            elif principio == "Ácido alendrónico":
                nombre = (
                    "Ácido alendrónico Almus"
                    if "almus" in alias_normalizado
                    else "Ácido alendrónico"
                )

            elif principio == "Pitavastatina" and "alipza" in alias_normalizado:
                nombre = "Alipza (pitavastatina)"

            elif principio == "Linagliptina" and "trajenta" in alias_normalizado:
                nombre = "Trajenta (linagliptina)"

            elif principio == "Nitroglicerina" and "nitrofix" in alias_normalizado:
                nombre = "Nitrofix"

            elif principio == "Nitroglicerina" and "minitran" in alias_normalizado:
                nombre = "Minitran"

            else:
                nombre = principio

            encontrados.append(nombre)

    return list(dict.fromkeys(encontrados))


# =========================================================
# TIPO DE ALERTA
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
    # En las interacciones, extraer solo el mecanismo
    # situado entre EFECTO e IMPORTANCIA.
    if detectar_tipo(bloque) == "Interacción":
        cuerpo = bloque.split("Alerta Revisada")[-1]

        match = re.search(
            r"\bEFECTO\s+(.*?)\s+\bIMPORTANCIA\b",
            cuerpo,
            flags=re.IGNORECASE | re.DOTALL
        )

        if match:
            motivo = re.sub(r"\s+", " ", match.group(1)).strip()
            motivo = motivo.strip(" .,:;-")
            return motivo.capitalize()

        # Alternativa para alertas cuyo mecanismo no comienza por EFECTO.
        match = re.search(
            r"\b(AUMENTO|DISMINUCIÓN|DISMINUCION)\s+(.*?)"
            r"\s+\bIMPORTANCIA\b",
            cuerpo,
            flags=re.IGNORECASE | re.DOTALL
        )

        if match:
            motivo = (
                match.group(1) + " " + match.group(2)
            )
            motivo = re.sub(r"\s+", " ", motivo).strip()
            return motivo.capitalize()

    # Para el resto de alertas, conservar la detección
    # de motivos que ya funcionaba.
    cabecera = bloque.split("Crear incidencia")[0]
    cabecera_normalizada = normalizar(cabecera)
    coincidencias = []

    for motivo in MOTIVOS:
        motivo_normalizado = normalizar(motivo)

        patron = (
            r"(?<![a-z0-9])"
            + re.escape(motivo_normalizado)
            + r"(?![a-z0-9])"
        )

        for coincidencia in re.finditer(
            patron,
            cabecera_normalizada
        ):
            coincidencias.append(
                (coincidencia.start(), motivo)
            )

    if coincidencias:
        coincidencias.sort(key=lambda x: x[0])
        return coincidencias[-1][1].capitalize()

    return "No identificado"


# =========================================================
# RESÚMENES
# =========================================================

def extraer_resumen(bloque, tipo, medicamentos, motivo):
    texto = normalizar(bloque)
    meds = normalizar(" ".join(medicamentos))
    motivo_normalizado = normalizar(motivo)

    if tipo == "Interacción":

        if "carbonato calcico" in meds and "alendronico" in meds:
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

    if tipo == "Precaución":

        if "metamizol" in meds and "angina de pecho" in motivo_normalizado:
            return (
                "En pacientes con angina de pecho debe tenerse en "
                "cuenta el riesgo de hipotensión asociado al metamizol."
            )

        if "metamizol" in meds and "cardiopatia isquemica" in motivo_normalizado:
            return (
                "El metamizol puede producir hipotensión. Se recomienda "
                "tener precaución en pacientes con cardiopatía isquémica."
            )

        if "pitavastatina" in meds and "dolor" in motivo_normalizado:
            return (
                "La alerta advierte del riesgo de lesión muscular "
                "y rabdomiólisis asociado a pitavastatina."
            )

        if "linagliptina" in meds and "diabetes" in motivo_normalizado:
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

    if tipo == "Reacción adversa":
        return (
            "La alerta recoge una posible reacción adversa asociada "
            "al medicamento. No implica que se haya producido en el paciente."
        )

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
# IMPORTANCIA ORIENTATIVA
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
# TABLA HTML CON TEXTO COMPLETO Y COLORES
# =========================================================

def crear_tabla_html(df):
    colores = {
        "Alta": "#FCE4EC",
        "Media": "#FFF4CC",
        "Baja": "#E2F0D9"
    }

    columnas = [
        "Tipo",
        "Fármacos implicados",
        "Motivo",
        "Importancia",
        "Resumen",
        "Nº alertas"
    ]

    html_tabla = """
    <style>
    .tabla-alertas {
        width: 100%;
        border-collapse: collapse;
        font-size: 14px;
        table-layout: fixed;
    }
    .tabla-alertas th {
        background-color: #E8E8E8;
        padding: 12px 9px;
        border: 1px solid #cccccc;
        text-align: left;
        color: #222222;
    }
    .tabla-alertas td {
        padding: 12px 9px;
        border: 1px solid #cccccc;
        vertical-align: top;
        white-space: normal;
        overflow-wrap: anywhere;
        word-break: normal;
        line-height: 1.5;
        color: #222222;
    }
    .tabla-alertas th:nth-child(1) { width: 10%; }
    .tabla-alertas th:nth-child(2) { width: 19%; }
    .tabla-alertas th:nth-child(3) { width: 14%; }
    .tabla-alertas th:nth-child(4) { width: 11%; }
    .tabla-alertas th:nth-child(5) { width: 39%; }
    .tabla-alertas th:nth-child(6) { width: 7%; }
    </style>
    <table class="tabla-alertas">
    <thead><tr>
    """

    for columna in columnas:
        html_tabla += f"<th>{html.escape(columna)}</th>"

    html_tabla += "</tr></thead><tbody>"

    for _, fila in df.iterrows():
        color = colores.get(fila["Importancia"], "#FFFFFF")
        html_tabla += f'<tr style="background-color:{color}">'

        for columna in columnas:
            valor = html.escape(str(fila[columna]))
            html_tabla += f"<td>{valor}</td>"

        html_tabla += "</tr>"

    html_tabla += "</tbody></table>"

    return html_tabla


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
            resultados = [
                analizar_alerta(bloque)
                for bloque in bloques
            ]

            st.session_state["resultado_analisis"] = pd.DataFrame(
                resultados
            )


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

    st.markdown(
        crear_tabla_html(df),
        unsafe_allow_html=True
    )

    st.write(
        f"**Total de alertas detectadas: {len(df)}**"
    )

    salida = io.StringIO()

    df.to_csv(
        salida,
        index=False,
        sep=";"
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
