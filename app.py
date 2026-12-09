
import streamlit as st
import re
import csv
import io
import unicodedata

# ==================================================
# CONFIGURACIÓN
# ==================================================

st.set_page_config(
    page_title="Analizador de alertas NODOFARMA",
    page_icon="💊",
    layout="wide"
)

# ==================================================
# CONTRASEÑA
# ==================================================

if "autenticado" not in st.session_state:
    st.session_state.autenticado = False

if not st.session_state.autenticado:
    st.title("Analizador de alertas NODOFARMA")

    password = st.text_input(
        "Introduce la contraseña",
        type="password"
    )

    if st.button("Entrar"):
        if password == st.secrets["APP_PASSWORD"]:
            st.session_state.autenticado = True
            st.rerun()
        else:
            st.error("Contraseña incorrecta.")

    st.stop()

# ==================================================
# TÍTULO
# ==================================================

st.title("💊 Analizador de alertas NODOFARMA")

st.write(
    "Pega el texto de las alertas de NODOFARMA para "
    "obtener una tabla organizada."
)

st.info(
    "No introduzcas nombres, DNI ni otros datos que "
    "permitan identificar a pacientes."
)

# ==================================================
# NORMALIZACIÓN
# ==================================================

def normalizar(texto):
    texto = str(texto or "").upper()
    texto = unicodedata.normalize("NFD", texto)

    return "".join(
        c for c in texto
        if unicodedata.category(c) != "Mn"
    )


def limpiar_linea(texto):
    texto = re.sub(r"\*\*", "", texto)
    texto = re.sub(r"^\\?\-\s*", "", texto)
    return texto.strip()


# ==================================================
# MEDICAMENTOS
# ==================================================

MEDICAMENTOS = {
    "CITALOPRAM": ["Citalopram"],
    "APIXABAN": ["Apixaban", "Apixabán", "Eliquis"],
    "METAMIZOL": ["Metamizol", "Nolotil"],
    "FUROSEMIDA": ["Furosemida"],
    "BISOPROLOL": ["Bisoprolol"],
    "LINAGLIPTINA": ["Linagliptina", "Trajenta"],
    "ALENDRONATO": ["Alendronato", "Ácido alendrónico"],
    "CARBONATO DE CALCIO": [
        "Carbonato cálcico",
        "Carbonato de calcio"
    ],
    "PITAVASTATINA": ["Pitavastatina", "Alipza"],
    "NITROGLICERINA": ["Nitroglicerina", "Nitrofix", "Minitran"]
}

# ==================================================
# LIMPIAR IMÁGENES Y FORMATO
# ==================================================

def limpiar_texto(texto):

    texto = texto.replace("\r\n", "\n").replace("\r", "\n")

    texto = re.sub(
        r"\[image\]\(https?://[^)]*\)",
        "",
        texto,
        flags=re.IGNORECASE
    )

    return texto


# ==================================================
# RECONOCER ENCABEZADOS
# ==================================================

def es_encabezado(linea):

    linea = limpiar_linea(linea)
    linea = normalizar(linea)

    patron = (
        r"^(INTERACCION|"
        r"REACCION\s+ADVERSA|"
        r"CONTRAINDICACION|"
        r"PRECAUCION|"
        r"DUPLICIDAD)\s*:?\s*$"
    )

    return bool(re.match(patron, linea))


# ==================================================
# SEPARAR ALERTAS
# ==================================================

def extraer_bloques(texto):

    texto = limpiar_texto(texto)

    lineas = texto.splitlines()

    posiciones = []

    for i, linea in enumerate(lineas):

        if es_encabezado(linea):
            posiciones.append(i)

    if not posiciones:
        return [texto.strip()] if texto.strip() else []

    bloques = []

    for i, inicio in enumerate(posiciones):

        if i + 1 < len(posiciones):
            final = posiciones[i + 1]
        else:
            final = len(lineas)

        bloque = "\n".join(lineas[inicio:final]).strip()

        if bloque:
            bloques.append(bloque)

    return bloques


# ==================================================
# IDENTIFICAR TIPO
# ==================================================

def detectar_tipo(texto):

    primera_linea = ""

    for linea in texto.splitlines():

        if linea.strip():
            primera_linea = limpiar_linea(linea)
            break

    encabezado = normalizar(primera_linea)

    tipos = {
        "INTERACCION": "Interacción",
        "REACCION ADVERSA": "Reacción adversa",
        "CONTRAINDICACION": "Contraindicación",
        "PRECAUCION": "Precaución",
        "DUPLICIDAD": "Duplicidad"
    }

    return tipos.get(encabezado, "No identificado")


# ==================================================
# IDENTIFICAR MEDICAMENTOS
# ==================================================

def detectar_medicamentos(texto):

    texto_norm = normalizar(texto)
    encontrados = []

    for principio, nombres in MEDICAMENTOS.items():

        for nombre in nombres:

            if normalizar(nombre) in texto_norm:

                marca = None

                for posible_marca in nombres:

                    if (
                        normalizar(posible_marca) != normalizar(principio)
                        and normalizar(posible_marca) in texto_norm
                    ):
                        marca = posible_marca
                        break

                if marca:
                    nombre_final = f"{marca} ({principio.title()})"
                else:
                    nombre_final = principio.title()

                if nombre_final not in encontrados:
                    encontrados.append(nombre_final)

                break

    return encontrados


# ==================================================
# EXTRAER MEDICAMENTOS DEL ENCABEZADO
# ==================================================

def extraer_farmacos(texto):

    lineas = texto.splitlines()
    lineas_iniciales = []

    for linea in lineas[1:]:

        linea = limpiar_linea(linea)

        if not linea:
            continue

        linea_norm = normalizar(linea)

        if "CREAR INCIDENCIA" in linea_norm:
            break

        if "ALERTA REVISADA" in linea_norm:
            break

        lineas_iniciales.append(linea)

    zona_medicamentos = "\n".join(lineas_iniciales)

    return detectar_medicamentos(zona_medicamentos)


# ==================================================
# EXTRAER MOTIVO
# ==================================================

def detectar_motivo(texto, tipo):

    lineas = [limpiar_linea(x) for x in texto.splitlines()]
    lineas = [x for x in lineas if x]

    for i, linea in enumerate(lineas):

        if "CREAR INCIDENCIA" in normalizar(linea):

            if i > 0:
                return lineas[i - 1]

    if tipo == "Duplicidad":

        if "RIESGO DE SOBREDOSIS" in normalizar(texto):
            return "Riesgo de sobredosis"

        return "Duplicidad de tratamiento"

    return "No identificado"


# ==================================================
# CLASIFICACIÓN ORIENTATIVA
# ==================================================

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


# ==================================================
# EXTRAER APARTADOS DE ADVERTENCIAS
# ==================================================

def extraer_secciones(texto):

    patron = re.compile(
        r"\\?\-\s*\[([^\]]+)\]\s*[:.]?\s*(.*?)"
        r"(?=\s*\\?\-\s*\[[^\]]+\]|$)",
        flags=re.IGNORECASE | re.DOTALL
    )

    secciones = []

    for m in patron.finditer(texto):

        titulo = normalizar(m.group(1))

        contenido = re.sub(
            r"\s+",
            " ",
            m.group(2)
        ).strip()

        secciones.append((titulo, contenido))

    return secciones


# ==================================================
# ADVERTENCIA ESPECÍFICA DE CADA PRECAUCIÓN
# ==================================================

def extraer_advertencia_precaucion(texto, motivo):

    secciones = extraer_secciones(texto)

    motivo_norm = normalizar(motivo)

    equivalencias = {

        "DOLOR": [
            "RABDOMIOLISIS"
        ],

        "DIABETES": [
            "DIABETES MELLITUS TIPO 1",
            "PANCREATITIS"
        ],

        "ANGINA DE PECHO": [
            "HIPOTENSION"
        ],

        "CARDIOPATIA ISQUEMICA": [
            "HIPOTENSION"
        ]
    }

    etiquetas = equivalencias.get(
        motivo_norm,
        [motivo_norm]
    )

    # Caso específico de TRAJENTA y diabetes:
    # La advertencia aparece al principio del texto,
    # sin un título entre corchetes.

    if motivo_norm == "DIABETES":

        coincidencia = re.search(
            r"ALERTA\s+REVISADA\s*(.*?)"
            r"(?=\s*\\?\-\s*\[PANCREATITIS\])",
            texto,
            flags=re.IGNORECASE | re.DOTALL
        )

        if coincidencia:

            contenido = re.sub(
                r"\s+",
                " ",
                coincidencia.group(1)
            ).strip()

            if contenido:
                return contenido[:900]

    # Buscar la sección relacionada con el motivo.

    for etiqueta in etiquetas:

        for titulo, contenido in secciones:

            if etiqueta in titulo:
                return contenido[:900]

    return resumen_texto_original(texto)


# ==================================================
# RESUMEN DEL TEXTO ORIGINAL
# ==================================================

def resumen_texto_original(texto):

    coincidencia = re.search(
        r"ALERTA\s+REVISADA\s*(.*)",
        texto,
        flags=re.IGNORECASE | re.DOTALL
    )

    if coincidencia:
        contenido = coincidencia.group(1).strip()
    else:
        contenido = texto

    contenido = re.sub(r"\s+", " ", contenido)

    return contenido[:900]


# ==================================================
# RESUMEN DE CADA TIPO
# ==================================================

def extraer_resumen(texto, tipo, motivo):

    t = normalizar(texto)

    if tipo == "Precaución":

        return extraer_advertencia_precaucion(
            texto,
            motivo
        )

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
                "síntomas."
            )

        if "HIPOGLUCEM" in t:
            return (
                "La alerta señala una posible alteración del control "
                "glucémico y riesgo de hipoglucemia."
            )

        if "DIURETICO" in t and (
            "AINE" in t or "METAMIZOL" in t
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

        return resumen_texto_original(texto)

    if tipo == "Duplicidad":

        if "SOBREDOSIS" in t:
            return (
                "La duplicidad puede provocar una dosis total excesiva "
                "del medicamento y aumentar el riesgo de sobredosis."
            )

        return resumen_texto_original(texto)

    if tipo == "Contraindicación":
        return resumen_texto_original(texto)

    if tipo == "Reacción adversa":
        return (
            "La ficha del medicamento recoge posibles reacciones "
            "adversas. La alerta no confirma que se hayan producido "
            "en el paciente. "
            + resumen_texto_original(texto)
        )

    return resumen_texto_original(texto)


# ==================================================
# ANALIZAR UNA ALERTA
# ==================================================

def analizar_alerta(texto):

    tipo = detectar_tipo(texto)

    farmacos = extraer_farmacos(texto)

    motivo = detectar_motivo(texto, tipo)

    importancia = clasificar_importancia(
        texto,
        tipo
    )

    resumen = extraer_resumen(
        texto,
        tipo,
        motivo
    )

    if farmacos:
        farmacos_texto = " + ".join(farmacos)
    else:
        farmacos_texto = "No identificados"

    return {
        "Tipo": tipo,
        "Fármacos implicados": farmacos_texto,
        "Motivo": motivo,
        "Importancia": importancia,
        "Resumen / advertencia": resumen,
        "Nº alertas": 1
    }


# ==================================================
# ENTRADA DE TEXTO
# ==================================================

texto_usuario = st.text_area(
    "Pega aquí el texto de NODOFARMA:",
    height=350,
    placeholder="Pega aquí una o varias alertas..."
)


# ==================================================
# BOTÓN DE ANÁLISIS
# ==================================================

if st.button("Analizar alertas", type="primary"):

    if not texto_usuario.strip():

        st.warning("Primero debes pegar el texto de las alertas.")

    else:

        bloques = extraer_bloques(texto_usuario)

        resultados = [
            analizar_alerta(bloque)
            for bloque in bloques
        ]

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
                row_height=140,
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
                        width="medium"
                    ),
                    "Importancia": st.column_config.TextColumn(
                        "Importancia",
                        width="medium"
                    ),
                    "Resumen / advertencia": st.column_config.TextColumn(
                        "Resumen / advertencia",
                        width="large"
                    ),
                    "Nº alertas": st.column_config.NumberColumn(
                        "Nº alertas",
                        width="small"
                    )
                }
            )

            salida = io.StringIO()

            escritor = csv.DictWriter(
                salida,
                fieldnames=[
                    "Tipo",
                    "Fármacos implicados",
                    "Motivo",
                    "Importancia",
                    "Resumen / advertencia",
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


# ==================================================
# AVISO
# ==================================================

st.divider()

st.caption(
    "La clasificación de importancia es orientativa y no corresponde "
    "a una clasificación oficial de NODOFARMA. Los resultados deben "
    "ser revisados y validados por el farmacéutico. Esta herramienta "
    "facilita la organización de la información y no sustituye "
    "el criterio profesional."
)
