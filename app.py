
import streamlit as st
import pandas as pd
import re
import html
import unicodedata
import io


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
    "Citalopram": [
        "citalopram",
        "citalopram combix"
    ],
    "Apixabán": [
        "apixaban",
        "eliquis"
    ],
    "Metamizol": [
        "metamizol",
        "nolotil",
        "metamizol alter",
        "metamizol alter efg"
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
        "alendronico semanal almus",
        "acido alendronico almus",
        "alendronico almus"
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
        "minitran",
        "nitrofix"
    ],
    "Ibuprofeno": [
        "ibuprofeno",
        "ibuprofeno cinfa"
    ],
    "Naproxeno": [
        "naproxeno",
        "naprosyn"
    ],
    "Omeprazol": [
        "omeprazol",
        "omeprazol cinfa"
    ],
    "Metformina": [
        "metformina",
        "metformina cinfa",
        "metformina normon"
    ],
    "Insulina": [
        "insulina",
        "lantus",
        "toujeo",
        "novorapid",
        "humalog",
        "levemir"
    ],
    "Amlodipino": [
        "amlodipino",
        "norvas"
    ],
    "Losartán": [
        "losartan",
        "cozaar"
    ],
    "Enalapril": [
        "enalapril",
        "renitec"
    ],
    "Acenocumarol": [
        "acenocumarol",
        "sintrom"
    ],
    "Ácido acetilsalicílico": [
        "acido acetilsalicilico",
        "aas",
        "adiro"
    ],
    "Atorvastatina": [
        "atorvastatina",
        "zarator"
    ],
    "Simvastatina": [
        "simvastatina",
        "zocor"
    ],
    "Clopidogrel": [
        "clopidogrel",
        "plavix"
    ],
    "Sertralina": [
        "sertralina",
        "besitran"
    ],
    "Escitalopram": [
        "escitalopram",
        "cipralex"
    ],
    "Tramadol": [
        "tramadol",
        "adolonta"
    ],
    "Pregabalina": [
        "pregabalina",
        "lyrica"
    ],
    "Gabapentina": [
        "gabapentina",
        "neurontin"
    ],
    "Levotiroxina": [
        "levotiroxina",
        "eutirox",
        "synthroid"
    ],
    "Prednisona": [
        "prednisona",
        "dacortin"
    ],
    "Metotrexato": [
        "metotrexato",
        "metoject"
    ],
    "Furoato de mometasona": [
        "mometasona",
        "elocom"
    ],
    "Colecalciferol": [
        "colecalciferol",
        "vitamina d3",
        "deltius",
        "hidroferol"
    ]
}


# Nombres comerciales preferentes cuando se detectan en el encabezado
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

def normalizar(texto):
    texto = str(texto).lower()
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(
        caracter for caracter in texto
        if unicodedata.category(caracter) != "Mn"
    )
    texto = re.sub(r"\s+", " ", texto)
    return texto.strip()


def limpiar_texto(texto):
    texto = re.sub(r"!\[.*?\]\(.*?\)", "", texto)
    texto = re.sub(r"\[image\]\(.*?\)", "", texto)
    texto = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", texto)
    texto = texto.replace("**", "")
    texto = texto.replace("__", "")
    texto = texto.replace("\r", "")
    return texto.strip()


def contiene_alias(texto_normalizado, alias):
    alias_normalizado = normalizar(alias)

    patron = (
        r"(?<![a-z0-9])"
        + re.escape(alias_normalizado)
        + r"(?![a-z0-9])"
    )

    return re.search(patron, texto_normalizado) is not None


# =========================================================
# IDENTIFICAR EL TIPO DE ALERTA
# =========================================================

TIPOS_ALERTA = [
    "CONTRAINDICACIÓN",
    "INTERACCIÓN",
    "PRECAUCIÓN",
    "REACCIÓN ADVERSA",
    "DUPLICIDAD"
]


def detectar_tipo(texto):
    primeras_lineas = texto.splitlines()[:5]

    for linea in primeras_lineas:
        linea_limpia = limpiar_texto(linea)
        linea_normalizada = normalizar(linea_limpia)

        for tipo in TIPOS_ALERTA:
            if normalizar(tipo) == linea_normalizada:
                return tipo.title()

    return "Otra"


# =========================================================
# SEPARAR LAS ALERTAS
# =========================================================

def extraer_bloques(texto):
    """
    Cada alerta comienza en una línea que contiene el tipo.
    Admite el formato de NODOFARMA:
    [image](URL)INTERACCIÓN
    """

    texto = texto.replace("\r\n", "\n").replace("\r", "\n")

    patron = re.compile(
        r"(?im)^[ \t]*"
        r"(?:\[image\]\([^)\n]*\)[ \t]*)?"
        r"(CONTRAINDICACI[ÓO]N|INTERACCI[ÓO]N|"
        r"PRECAUCI[ÓO]N|REACCI[ÓO]N[ \t]+ADVERSA|DUPLICIDAD)"
        r"[ \t]*$"
    )

    coincidencias = list(patron.finditer(texto))

    if not coincidencias:
        return []

    bloques = []

    for i, coincidencia in enumerate(coincidencias):
        inicio = coincidencia.start()

        if i + 1 < len(coincidencias):
            final = coincidencias[i + 1].start()
        else:
            final = len(texto)

        bloque = texto[inicio:final].strip()

        if bloque:
            bloques.append(bloque)

    return bloques


# =========================================================
# IDENTIFICAR MEDICAMENTOS DE CADA ALERTA
# =========================================================

def detectar_medicamentos(texto):
    """
    Busca medicamentos únicamente en el encabezado de ESA alerta.
    No busca en el texto completo ni en el cuerpo de otras alertas.
    """

    if "Crear incidencia" in texto:
        encabezado = texto.split("Crear incidencia")[0]
    else:
        encabezado = texto

    encabezado_limpio = limpiar_texto(encabezado)
    encabezado_normalizado = normalizar(encabezado_limpio)

    medicamentos_encontrados = []

    for medicamento, alias_list in MEDICAMENTOS.items():
        alias_detectados = []

        for alias in alias_list:
            if contiene_alias(encabezado_normalizado, alias):
                alias_detectados.append(alias)

        if alias_detectados:
            alias_elegido = max(alias_detectados, key=len)
            nombre_visible = NOMBRES_COMERCIALES.get(
                normalizar(alias_elegido),
                medicamento
            )

            if nombre_visible not in medicamentos_encontrados:
                medicamentos_encontrados.append(nombre_visible)

    # Si no se reconoce ningún medicamento del diccionario,
    # intenta recuperar el nombre del producto desde el encabezado.
    if not medicamentos_encontrados:
        lineas = [
            limpiar_texto(linea).strip()
            for linea in encabezado.splitlines()
        ]

        lineas = [
            linea for linea in lineas
            if linea
            and normalizar(linea) not in [
                normalizar(tipo) for tipo in TIPOS_ALERTA
            ]
        ]

        if lineas:
            candidatos = []

            for linea in lineas:
                linea_norm = normalizar(linea)

                if any(
                    palabra in linea_norm
                    for palabra in [
                        "mg", "mcg", "comprimido", "capsula",
                        "efg", "solucion", "inyectable",
                        "recubierto", "frasco", "parche"
                    ]
                ):
                    candidatos.append(linea)

            if candidatos:
                medicamentos_encontrados = [candidatos[0]]

    if medicamentos_encontrados:
        return " + ".join(medicamentos_encontrados)

    return "No identificado"


# =========================================================
# IDENTIFICAR EL MOTIVO DE CADA ALERTA
# =========================================================

def detectar_motivo(texto):
    tipo = detectar_tipo(texto)

    # En interacciones, el motivo está entre EFECTO e IMPORTANCIA.
    if tipo == "Interacción":
        patron = re.search(
            r"EFECTO\s*(.*?)\s*IMPORTANCIA",
            texto,
            flags=re.IGNORECASE | re.DOTALL
        )

        if patron:
            motivo = limpiar_texto(patron.group(1))
            motivo = re.sub(r"\s+", " ", motivo).strip()

            if motivo:
                return motivo

    # Para el resto de alertas, el motivo es la última línea
    # del encabezado antes de "Crear incidencia".
    if "Crear incidencia" in texto:
        encabezado = texto.split("Crear incidencia")[0]
    else:
        encabezado = texto

    lineas = [
        limpiar_texto(linea).strip()
        for linea in encabezado.splitlines()
    ]

    lineas = [linea for linea in lineas if linea]

    # Eliminar el tipo de alerta.
    lineas = [
        linea for linea in lineas
        if normalizar(linea) not in [
            normalizar(tipo_alerta)
            for tipo_alerta in TIPOS_ALERTA
        ]
    ]

    # El motivo suele ser la última línea del encabezado.
    if lineas:
        return lineas[-1]

    return "No identificado"


# =========================================================
# RESUMEN DE LAS ALERTAS
# =========================================================

def extraer_resumen(texto, tipo, medicamentos, motivo):
    meds = normalizar(medicamentos)
    motivo_norm = normalizar(motivo)
    cuerpo = normalizar(texto)

    # -------------------------
    # INTERACCIONES
    # -------------------------

    if tipo == "Interacción":

        if (
            ("natecal" in meds or "carbonato calcico" in meds)
            and "alendronico" in meds
        ):
            return (
                "El calcio puede reducir la absorción del ácido "
                "alendrónico y disminuir su efecto. "
                "Conviene revisar la separación de las tomas."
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

        if "anticoagulante" in motivo_norm or "antitrombotico" in motivo_norm:
            return (
                "La combinación puede modificar el riesgo de sangrado. "
                "Conviene revisar los medicamentos implicados "
                "y vigilar posibles signos de hemorragia."
            )

        return (
            f"Interacción entre {medicamentos}. "
            f"El motivo indicado por NODOFARMA es: {motivo}. "
            "Revisar el mecanismo descrito en la alerta."
        )

    # -------------------------
    # CONTRAINDICACIONES
    # -------------------------

    if tipo == "Contraindicación":

        if "pitavastatina" in meds and "cirugia" in motivo_norm:
            return (
                "NODOFARMA señala una contraindicación relacionada "
                "con cirugía mayor por el riesgo de miopatía "
                "y rabdomiólisis."
            )

        return (
            f"NODOFARMA señala una contraindicación de "
            f"{medicamentos} en relación con {motivo}. "
            "Revisar la situación clínica y el tratamiento."
        )

    # -------------------------
    # PRECAUCIONES
    # -------------------------

    if tipo == "Precaución":

        if "metamizol" in meds and "angina" in motivo_norm:
            return (
                "En pacientes con angina de pecho debe tenerse en cuenta "
                "el riesgo de hipotensión asociado al metamizol."
            )

        if "metamizol" in meds and (
            "cardiopatia isquemica" in motivo_norm
            or "cardiopatia" in motivo_norm
        ):
            return (
                "El metamizol puede producir hipotensión. "
                "Debe tenerse precaución en pacientes con "
                "cardiopatía isquémica."
            )

        if "alendronico" in meds and "diabetes" in motivo_norm:
            return (
                "La diabetes aparece entre los posibles factores "
                "de riesgo que deben tenerse en cuenta durante "
                "el tratamiento con bisfosfonatos."
            )

        if "metamizol" in meds and "insuficiencia renal" in cuerpo:
            return (
                "La alerta recoge precauciones relacionadas con "
                "la función renal durante el tratamiento con metamizol."
            )

        return (
            f"Precaución de uso de {medicamentos} en relación con "
            f"{motivo}. Revisar las condiciones descritas "
            "en la alerta de NODOFARMA."
        )

    # -------------------------
    # REACCIONES ADVERSAS
    # -------------------------

    if tipo == "Reacción Adversa":
        return (
            f"NODOFARMA señala una posible reacción adversa "
            f"relacionada con {medicamentos}: {motivo}. "
            "La alerta no confirma que se haya producido en el paciente."
        )

    # -------------------------
    # DUPLICIDADES
    # -------------------------

    if tipo == "Duplicidad":
        return (
            f"Se ha detectado una posible duplicidad relacionada con "
            f"{medicamentos}. Comprobar principios activos, dosis "
            "y pauta para confirmar si existe duplicidad real."
        )

    return (
        f"Alerta relacionada con {medicamentos}. "
        f"Motivo indicado: {motivo}. "
        "Revisar el texto original de NODOFARMA."
    )


# =========================================================
# IMPORTANCIA ORIENTATIVA
# =========================================================

def clasificar_importancia(tipo, motivo, resumen):
    motivo_norm = normalizar(motivo)
    resumen_norm = normalizar(resumen)

    if tipo == "Contraindicación":
        return "Alta"

    if tipo == "Duplicidad":
        return "Alta"

    if tipo == "Interacción":
        if any(
            palabra in motivo_norm
            for palabra in [
                "hemorragia", "sangrado", "anticoagulante",
                "antitrombotico"
            ]
        ):
            return "Alta"

        return "Media"

    if tipo in ["Precaución", "Reacción Adversa"]:
        return "Media"

    return "Baja"


# =========================================================
# ANALIZAR TODAS LAS ALERTAS
# =========================================================

def analizar_alertas(texto):
    bloques = extraer_bloques(texto)

    resultados = []

    for numero, bloque in enumerate(bloques, start=1):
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

    html_tabla = """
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
        color: #222222;
        padding: 12px 9px;
        text-align: left;
        border: 1px solid #cccccc;
    }

    .tabla-alertas td {
        padding: 12px 9px;
        border: 1px solid #cccccc;
        vertical-align: top;
        white-space: normal;
        overflow-wrap: anywhere;
        word-break: normal;
        line-height: 1.45;
    }

    .tabla-alertas tr:hover {
        filter: brightness(0.98);
    }
    </style>

    <table class="tabla-alertas">
    <thead>
    <tr>
    """

    for columna in df.columns:
        html_tabla += f"<th>{html.escape(str(columna))}</th>"

    html_tabla += "</tr></thead><tbody>"

    for _, fila in df.iterrows():
        color = colores.get(fila["Importancia"], "#ffffff")

        html_tabla += f'<tr style="background-color:{color};">'

        for columna in df.columns:
            valor = html.escape(str(fila[columna]))
            html_tabla += f"<td>{valor}</td>"

        html_tabla += "</tr>"

    html_tabla += "</tbody></table>"

    return html_tabla


# =========================================================
# INTERFAZ PRINCIPAL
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
                "Comprueba que has copiado el contenido completo "
                "desde NODOFARMA."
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

                <span style="
                    background-color:#f8d7da;
                    padding:6px 12px;
                    border-radius:5px;
                    margin-right:8px;
                ">Alta</span>

                <span style="
                    background-color:#fff3cd;
                    padding:6px 12px;
                    border-radius:5px;
                    margin-right:8px;
                ">Media</span>

                <span style="
                    background-color:#d4edda;
                    padding:6px 12px;
                    border-radius:5px;
                ">Baja</span>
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
                "La clasificación de importancia y los resúmenes "
                "son orientativos. El farmacéutico debe revisar "
                "el contenido original de NODOFARMA y validar "
                "cada alerta antes de tomar decisiones."
            )


# =========================================================
# PIE DE PÁGINA
# =========================================================

st.divider()

st.caption(
    "Herramienta de apoyo para la revisión farmacéutica. "
    "No sustituye la valoración clínica del farmacéutico."
)
