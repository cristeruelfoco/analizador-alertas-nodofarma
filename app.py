
import streamlit as st
import pandas as pd
import re
import html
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
    "en una tabla. Cada alerta se analiza de forma independiente."
)


# =========================================================
# CONTRASEÑA
# =========================================================

if "autenticado" not in st.session_state:
    st.session_state.autenticado = False

if not st.session_state.autenticado:
    password = st.text_input("Introduce la contraseña", type="password")

    if st.button("Acceder"):
        if password == st.secrets["APP_PASSWORD"]:
            st.session_state.autenticado = True
            st.rerun()
        else:
            st.error("Contraseña incorrecta.")

    st.stop()


# =========================================================
# MEDICAMENTOS Y ALIAS
# =========================================================

MEDICAMENTOS = {
    "Citalopram": ["citalopram", "citalopram combix"],
    "Apixabán": ["apixaban", "eliquis"],
    "Metamizol": ["metamizol", "nolotil", "metamizol alter", "metamizol alter efg"],
    "Furosemida": ["furosemida", "seguril", "furosemida aurovitas"],
    "Bisoprolol": ["bisoprolol", "bisoprolol aurovitas"],
    "Linagliptina": ["linagliptina", "trajenta"],
    "Ácido alendrónico": [
        "acido alendronico", "alendronico acido", "alendronato",
        "acido alendronico semanal almus",
        "alendronico semanal almus",
        "acido alendronico almus",
        "alendronico almus"
    ],
    "Carbonato cálcico": [
        "natecal d flas", "natecal d", "calcio carbonato",
        "carbonato calcico", "carbonato de calcio"
    ],
    "Pitavastatina": ["pitavastatina", "alipza"],
    "Nitroglicerina": ["nitroglicerina", "minitran", "nitrofix"],
    "Ibuprofeno": ["ibuprofeno", "ibuprofeno cinfa"],
    "Naproxeno": ["naproxeno", "naprosyn"],
    "Omeprazol": ["omeprazol", "omeprazol cinfa"],
    "Metformina": ["metformina", "metformina cinfa", "metformina normon"],
    "Insulina": [
        "insulina", "lantus", "toujeo", "novorapid",
        "humalog", "levemir"
    ],
    "Amlodipino": ["amlodipino", "norvas"],
    "Losartán": ["losartan", "cozaar"],
    "Enalapril": ["enalapril", "renitec"],
    "Acenocumarol": ["acenocumarol", "sintrom"],
    "Ácido acetilsalicílico": ["acido acetilsalicilico", "aas", "adiro"],
    "Atorvastatina": ["atorvastatina", "zarator"],
    "Simvastatina": ["simvastatina", "zocor"],
    "Clopidogrel": ["clopidogrel", "plavix"],
    "Sertralina": ["sertralina", "besitran"],
    "Escitalopram": ["escitalopram", "cipralex"],
    "Tramadol": ["tramadol", "adolonta"],
    "Pregabalina": ["pregabalina", "lyrica"],
    "Gabapentina": ["gabapentina", "neurontin"],
    "Levotiroxina": ["levotiroxina", "eutirox", "synthroid"],
    "Prednisona": ["prednisona", "dacortin"],
    "Metotrexato": ["metotrexato", "metoject"],
    "Furoato de mometasona": ["mometasona", "elocom"],
    "Colecalciferol": ["colecalciferol", "vitamina d3", "deltius", "hidroferol"]
}

NOMBRES_COMERCIALES = {
    "natecal d flas": "Natecal D Flas",
    "natecal d": "Natecal D",
    "acido alendronico semanal almus": "Ácido alendrónico Almus",
    "alendronico semanal almus": "Ácido alendrónico Almus",
    "acido alendronico almus": "Ácido alendrónico Almus",
    "alendronico almus": "Ácido alendrónico Almus",
    "metamizol alter": "Metamizol Alter",
    "furosemida aurovitas": "Furosemida Aurovitas",
    "bisoprolol aurovitas": "Bisoprolol Aurovitas",
    "citalopram combix": "Citalopram Combix",
    "eliquis": "Eliquis (apixabán)",
    "alipza": "Alipza (pitavastatina)",
    "minitran": "Minitran (nitroglicerina)",
    "nolotil": "Nolotil (metamizol)",
    "trajenta": "Trajenta (linagliptina)",
    "sintrom": "Sintrom (acenocumarol)",
    "adiro": "Adiro (ácido acetilsalicílico)"
}


# =========================================================
# FUNCIONES GENERALES
# =========================================================

TIPOS_ALERTA = [
    "CONTRAINDICACIÓN",
    "INTERACCIÓN",
    "PRECAUCIÓN",
    "REACCIÓN ADVERSA",
    "DUPLICIDAD"
]


def normalizar(texto):
    texto = str(texto).lower()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(
        c for c in texto
        if unicodedata.category(c) != "Mn"
    )
    texto = re.sub(r"\s+", " ", texto)
    return texto.strip()


def limpiar_texto(texto):
    texto = re.sub(r"!\[.*?\]\(.*?\)", "", texto)
    texto = re.sub(r"\[image\]\(.*?\)", "", texto, flags=re.IGNORECASE)
    texto = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", texto)
    texto = texto.replace("**", "").replace("__", "")
    return texto.strip()


def contiene_alias(texto_normalizado, alias):
    alias_normalizado = normalizar(alias)
    patron = (
        r"(?<![a-z0-9])"
        + re.escape(alias_normalizado)
        + r"(?![a-z0-9])"
    )
    return re.search(patron, texto_normalizado) is not None


def tipo_en_linea(linea):
    """
    Reconoce el tipo aunque venga pegado a una imagen.
    """

    linea = linea.strip()

    # Eliminar una imagen Markdown si aparece en la misma línea.
    linea = re.sub(
        r"!\[.*?\]\([^)]*\)|\[image\]\([^)]*\)",
        "",
        linea,
        flags=re.IGNORECASE
    )

    linea = limpiar_texto(linea)
    linea_norm = normalizar(linea)

    for tipo in TIPOS_ALERTA:
        if linea_norm == normalizar(tipo):
            return tipo.title()

    return None


# =========================================================
# SEPARAR LAS ALERTAS
# =========================================================

def extraer_bloques(texto):
    """
    Localiza los encabezados recorriendo línea por línea.
    Funciona con imagen y tipo juntos, separados o sin imagen.
    """

    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    lineas = texto.split("\n")

    inicios = []
    posicion = 0
    inicio_imagen_pendiente = None

    for linea in lineas:
        tipo = tipo_en_linea(linea)

        if tipo:
            # Si la línea anterior era una imagen independiente,
            # comenzar el bloque desde esa imagen.
            if inicio_imagen_pendiente is not None:
                inicio = inicio_imagen_pendiente
            else:
                inicio = posicion

            inicios.append(inicio)
            inicio_imagen_pendiente = None

        else:
            # Guardar la posición de una imagen que venga sola.
            if re.search(
                r"^\s*(?:!\[.*?\]\([^)]*\)|\[image\]\([^)]*\))\s*$",
                linea,
                flags=re.IGNORECASE
            ):
                inicio_imagen_pendiente = posicion
            elif linea.strip():
                inicio_imagen_pendiente = None

        posicion += len(linea) + 1

    # Quitar posibles posiciones repetidas.
    inicios = sorted(set(inicios))

    if not inicios:
        return []

    bloques = []

    for i, inicio in enumerate(inicios):
        if i + 1 < len(inicios):
            final = inicios[i + 1]
        else:
            final = len(texto)

        bloque = texto[inicio:final].strip()

        if bloque:
            bloques.append(bloque)

    return bloques


# =========================================================
# IDENTIFICAR EL TIPO
# =========================================================

def detectar_tipo(texto):
    for linea in texto.splitlines()[:5]:
        tipo = tipo_en_linea(linea)
        if tipo:
            return tipo

    return "Otra"


# =========================================================
# IDENTIFICAR MEDICAMENTOS
# =========================================================

def detectar_medicamentos(texto):
    if "Crear incidencia" in texto:
        encabezado = texto.split("Crear incidencia")[0]
    else:
        encabezado = texto

    encabezado = limpiar_texto(encabezado)
    encabezado_norm = normalizar(encabezado)

    encontrados = []

    for medicamento, alias_list in MEDICAMENTOS.items():
        alias_detectados = [
            alias for alias in alias_list
            if contiene_alias(encabezado_norm, alias)
        ]

        if alias_detectados:
            alias_elegido = max(alias_detectados, key=len)

            nombre_visible = NOMBRES_COMERCIALES.get(
                normalizar(alias_elegido),
                medicamento
            )

            if nombre_visible not in encontrados:
                encontrados.append(nombre_visible)

    # Recuperación básica del nombre del medicamento si no
    # aparece en el diccionario.
    if not encontrados:
        lineas = [
            limpiar_texto(linea).strip()
            for linea in encabezado.splitlines()
        ]

        lineas = [
            linea for linea in lineas
            if linea and not tipo_en_linea(linea)
        ]

        candidatos = [
            linea for linea in lineas
            if re.search(
                r"\b(mg|mcg|comprimidos|capsulas|efg|solucion|parche)\b",
                normalizar(linea)
            )
        ]

        if candidatos:
            encontrados = [candidatos[0]]

    return " + ".join(encontrados) if encontrados else "No identificado"


# =========================================================
# IDENTIFICAR MOTIVO
# =========================================================

def detectar_motivo(texto):
    tipo = detectar_tipo(texto)

    if tipo == "Interacción":
        coincidencia = re.search(
            r"EFECTO\s*(.*?)\s*IMPORTANCIA",
            texto,
            flags=re.IGNORECASE | re.DOTALL
        )

        if coincidencia:
            motivo = limpiar_texto(coincidencia.group(1))
            motivo = re.sub(r"\s+", " ", motivo).strip()

            if motivo:
                return motivo

    if "Crear incidencia" in texto:
        encabezado = texto.split("Crear incidencia")[0]
    else:
        encabezado = texto

    lineas = [
        limpiar_texto(linea).strip()
        for linea in encabezado.splitlines()
    ]

    lineas = [
        linea for linea in lineas
        if linea and not tipo_en_linea(linea)
    ]

    if lineas:
        return lineas[-1]

    return "No identificado"


# =========================================================
# RESUMEN DE CADA ALERTA
# =========================================================

def extraer_resumen(texto, tipo, medicamentos, motivo):
    meds = normalizar(medicamentos)
    motivo_norm = normalizar(motivo)
    cuerpo = normalizar(texto)

    if tipo == "Interacción":

        if (
            ("natecal" in meds or "carbonato calcico" in meds)
            and "alendronico" in meds
        ):
            return (
                "El calcio puede reducir la absorción del ácido "
                "alendrónico y disminuir su efecto. Conviene revisar "
                "la separación de las tomas."
            )

        if "citalopram" in meds and "apixaban" in meds:
            return (
                "La combinación puede aumentar el riesgo de hemorragia. "
                "Conviene revisar posibles signos de sangrado."
            )

        if "metamizol" in meds and "furosemida" in meds:
            return (
                "El metamizol puede reducir el efecto diurético "
                "de la furosemida. Conviene valorar la respuesta "
                "al tratamiento."
            )

        if "bisoprolol" in meds and "linagliptina" in meds:
            return (
                "El betabloqueante puede enmascarar algunos síntomas "
                "de hipoglucemia. Conviene tenerlo en cuenta "
                "en el seguimiento."
            )

        if any(
            palabra in motivo_norm
            for palabra in ["anticoagulante", "antitrombotico", "hemorragia"]
        ):
            return (
                "La combinación puede modificar el riesgo de sangrado. "
                "Conviene revisar los medicamentos implicados."
            )

        return (
            f"Interacción entre {medicamentos}. Motivo indicado por "
            f"NODOFARMA: {motivo}. Revisar el mecanismo descrito "
            "en la alerta."
        )

    if tipo == "Contraindicación":

        if "pitavastatina" in meds and "cirugia" in motivo_norm:
            return (
                "NODOFARMA señala una contraindicación relacionada "
                "con cirugía mayor por el riesgo de miopatía "
                "y rabdomiólisis."
            )

        return (
            f"NODOFARMA señala una contraindicación de {medicamentos} "
            f"en relación con {motivo}. Revisar la alerta original."
        )

    if tipo == "Precaución":

        if "metamizol" in meds and "angina" in motivo_norm:
            return (
                "En pacientes con angina de pecho debe tenerse en cuenta "
                "el riesgo de hipotensión asociado al metamizol."
            )

        if "metamizol" in meds and "cardiopatia" in motivo_norm:
            return (
                "El metamizol puede producir hipotensión. Debe tenerse "
                "precaución en pacientes con cardiopatía isquémica."
            )

        if "alendronico" in meds and "diabetes" in motivo_norm:
            return (
                "La diabetes aparece entre los posibles factores de riesgo "
                "que deben tenerse en cuenta durante el tratamiento "
                "con bisfosfonatos."
            )

        if "metamizol" in meds and "insuficiencia renal" in cuerpo:
            return (
                "La alerta recoge precauciones relacionadas con la función "
                "renal durante el tratamiento con metamizol."
            )

        return (
            f"Precaución de uso de {medicamentos} en relación con "
            f"{motivo}. Revisar las condiciones descritas "
            "en la alerta de NODOFARMA."
        )

    if tipo == "Reacción Adversa":
        return (
            f"NODOFARMA señala una posible reacción adversa relacionada "
            f"con {medicamentos}: {motivo}. La alerta no confirma "
            "que se haya producido en el paciente."
        )

    if tipo == "Duplicidad":
        return (
            f"Se ha detectado una posible duplicidad relacionada con "
            f"{medicamentos}. Comprobar principios activos, dosis "
            "y pauta para confirmar si existe duplicidad real."
        )

    return (
        f"Alerta relacionada con {medicamentos}. Motivo indicado: "
        f"{motivo}. Revisar el texto original de NODOFARMA."
    )


# =========================================================
# IMPORTANCIA ORIENTATIVA
# =========================================================

def clasificar_importancia(tipo, motivo, resumen):
    motivo_norm = normalizar(motivo)

    if tipo == "Contraindicación":
        return "Alta"

    if tipo == "Duplicidad":
        return "Alta"

    if tipo == "Interacción":
        if any(
            palabra in motivo_norm
            for palabra in [
                "hemorragia", "sangrado",
                "anticoagulante", "antitrombotico"
            ]
        ):
            return "Alta"

        return "Media"

    if tipo in ["Precaución", "Reacción Adversa"]:
        return "Media"

    return "Baja"


# =========================================================
# ANALIZAR ALERTAS
# =========================================================

def analizar_alertas(texto):
    bloques = extraer_bloques(texto)
    resultados = []

    for bloque in bloques:
        tipo = detectar_tipo(bloque)
        medicamentos = detectar_medicamentos(bloque)
        motivo = detectar_motivo(bloque)

        resumen = extraer_resumen(
            bloque,
            tipo,
            medicamentos,
            motivo
        )

        importancia = clasificar_importancia(
            tipo,
            motivo,
            resumen
        )

        resultados.append({
            "Tipo": tipo,
            "Fármacos implicados": medicamentos,
            "Motivo": motivo,
            "Importancia": importancia,
            "Resumen": resumen,
            "Nº alertas": 1
        })

    return resultados


# =========================================================
# TABLA HTML
# =========================================================

def crear_tabla_html(df):
    colores = {
        "Alta": "#f8d7da",
        "Media": "#fff3cd",
        "Baja": "#d4edda"
    }

    tabla = """
    <style>
    .tabla-alertas {
        width: 100%;
        border-collapse: collapse;
        font-family: Arial, sans-serif;
        font-size: 14px;
        table-layout: fixed;
    }
    .tabla-alertas th {
        background-color: #e9ecef;
        color: #222;
        padding: 12px 9px;
        text-align: left;
        border: 1px solid #ccc;
    }
    .tabla-alertas td {
        padding: 12px 9px;
        border: 1px solid #ccc;
        vertical-align: top;
        white-space: normal;
        overflow-wrap: anywhere;
        line-height: 1.45;
    }
    </style>
    <table class="tabla-alertas">
    <thead><tr>
    """

    for columna in df.columns:
        tabla += f"<th>{html.escape(str(columna))}</th>"

    tabla += "</tr></thead><tbody>"

    for _, fila in df.iterrows():
        color = colores.get(fila["Importancia"], "#ffffff")
        tabla += f'<tr style="background-color:{color};">'

        for columna in df.columns:
            valor = html.escape(str(fila[columna]))
            tabla += f"<td>{valor}</td>"

        tabla += "</tr>"

    tabla += "</tbody></table>"

    return tabla


# =========================================================
# INTERFAZ
# =========================================================

st.subheader("Pegar alertas de NODOFARMA")

texto_alertas = st.text_area(
    "Pega aquí todas las alertas copiadas de NODOFARMA:",
    height=300,
    placeholder="Pega aquí el texto de una o varias alertas..."
)

if st.button("Analizar alertas", type="primary"):

    if not texto_alertas.strip():
        st.warning("Primero debes pegar las alertas.")

    else:
        resultados = analizar_alertas(texto_alertas)

        if not resultados:
            st.error(
                "No se han podido separar las alertas. "
                "Comprueba que has copiado el contenido completo."
            )

        else:
            df = pd.DataFrame(resultados)

            st.success(
                f"Se han identificado {len(df)} alertas."
            )

            st.subheader("Resultado del análisis")

            st.markdown(
                """
                **Leyenda de importancia**

                <span style="background-color:#f8d7da;padding:6px 12px;border-radius:5px;margin-right:8px;">Alta</span>
                <span style="background-color:#fff3cd;padding:6px 12px;border-radius:5px;margin-right:8px;">Media</span>
                <span style="background-color:#d4edda;padding:6px 12px;border-radius:5px;">Baja</span>
                """,
                unsafe_allow_html=True
            )

            st.markdown(
                crear_tabla_html(df),
                unsafe_allow_html=True
            )

            st.subheader("Descargar resultados")

            csv = df.to_csv(
                index=False,
                sep=";",
                encoding="utf-8-sig"
            )

            st.download_button(
                label="📥 Descargar tabla en CSV",
                data=csv,
                file_name="analisis_alertas_nodofarma.csv",
                mime="text/csv"
            )

            st.info(
                "La clasificación de importancia y los resúmenes son "
                "orientativos. El farmacéutico debe revisar el contenido "
                "original de NODOFARMA y validar cada alerta."
            )


st.divider()

st.caption(
    "Herramienta de apoyo para la revisión farmacéutica. "
    "No sustituye la valoración clínica del farmacéutico."
)
