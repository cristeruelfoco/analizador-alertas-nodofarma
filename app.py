
import streamlit as st
import re
import csv
import io
import unicodedata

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
    "Pega el texto de las alertas para obtener una tabla "
    "organizada y facilitar su revisión farmacéutica."
)

st.info(
    "No introduzcas nombres, DNI, datos de contacto ni otros "
    "datos que permitan identificar a pacientes."
)


# --------------------------------------------------
# NORMALIZACIÓN
# --------------------------------------------------

def normalizar(texto):
    texto = str(texto or "").upper()
    texto = unicodedata.normalize("NFD", texto)
    return "".join(
        c for c in texto if unicodedata.category(c) != "Mn"
    )


def limpiar_linea(texto):
    texto = re.sub(r"\*\*", "", texto)
    texto = re.sub(r"^[-•]\s*", "", texto)
    return texto.strip()


# --------------------------------------------------
# MEDICAMENTOS Y MARCAS
# --------------------------------------------------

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


# --------------------------------------------------
# ENCABEZADOS DE ALERTA
# --------------------------------------------------

PATRON_ENCABEZADO = re.compile(
    r"(?im)(?:^[ \t]*|\[image\]\(https?://[^)\n]+\)[ \t]*)"
    r"\*{0,2}(INTERACCION|REACCION\s+ADVERSA|"
    r"CONTRAINDICACION|PRECAUCION|DUPLICIDAD)\*{0,2}[ \t]*"
)


def extraer_bloques(texto):
    """
    Cada encabezado real inicia una alerta nueva.
    Reconoce imágenes Markdown delante del encabezado,
    incluso si aparecen pegadas al texto anterior.
    """

    texto = texto.replace("\r\n", "\n").replace("\r", "\n")

    coincidencias = list(PATRON_ENCABEZADO.finditer(texto))

    if not coincidencias:
        return [texto.strip()] if texto.strip() else []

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


# --------------------------------------------------
# IDENTIFICAR EL TIPO SOLO POR EL ENCABEZADO
# --------------------------------------------------

def detectar_tipo(texto):
    coincidencia = re.match(
        r"^[ \t]*(?:\[image\]\(https?://[^)\n]+\)[ \t]*)?"
        r"\*{0,2}(INTERACCION|REACCION\s+ADVERSA|"
        r"CONTRAINDICACION|PRECAUCION|DUPLICIDAD)\*{0,2}",
        texto,
        flags=re.IGNORECASE
    )

    if not coincidencia:
        return "No identificado"

    encabezado = normalizar(coincidencia.group(1))

    tipos = {
        "INTERACCION": "Interacción",
        "REACCION ADVERSA": "Reacción adversa",
        "CONTRAINDICACION": "Contraindicación",
        "PRECAUCION": "Precaución",
        "DUPLICIDAD": "Duplicidad"
    }

    return tipos.get(encabezado, "No identificado")


# --------------------------------------------------
# EXTRAER MEDICAMENTOS DEL ENCABEZADO DE CADA ALERTA
# --------------------------------------------------

def extraer_farmacos(texto):
    lineas = texto.splitlines()
    lineas_limpias = []

    for linea in lineas:
        linea = limpiar_linea(linea)

        if not linea:
            continue

        if "[image]" in linea.lower():
            linea = re.sub(
                r"\[image\]\(https?://[^)]+\)",
                "",
                linea,
                flags=re.IGNORECASE
            ).strip()

        if linea:
            lineas_limpias.append(linea)

    # El encabezado es la primera línea.
    # Los medicamentos aparecen antes de "Crear incidencia".
    lineas_iniciales = []

    for linea in lineas_limpias[1:]:
        if "CREAR INCIDENCIA" in normalizar(linea):
            break
        if "ALERTA REVISADA" in normalizar(linea):
            break
        lineas_iniciales.append(linea)

    encontrados = []

    for linea in lineas_iniciales:
        linea_norm = normalizar(linea)

        for principio, nombres in MEDICAMENTOS.items():
            for nombre in nombres:
                if normalizar(nombre) in linea_norm:
                    # Mostrar marca si aparece en el encabezado.
                    marca = None

                    for posible_marca in nombres:
                        if normalizar(posible_marca) in linea_norm:
                            if normalizar(posible_marca) != normalizar(principio):
                                marca = posible_marca
                                break

                    if marca:
                        nombre_mostrar = f"{marca} ({principio.lower()})"
                    else:
                        nombre_mostrar = principio.title()

                    if nombre_mostrar not in encontrados:
                        encontrados.append(nombre_mostrar)

    return encontrados


# --------------------------------------------------
# EXTRAER EL MOTIVO DEL ENCABEZADO
# --------------------------------------------------

def detectar_motivo(texto, tipo):
    lineas = [limpiar_linea(x) for x in texto.splitlines()]
    lineas = [x for x in lineas if x]

    # El motivo suele ser la línea inmediatamente anterior
    # a "Crear incidencia".
    for i, linea in enumerate(lineas):
        if "CREAR INCIDENCIA" in normalizar(linea):
            if i > 0:
                motivo = lineas[i - 1]
                motivo = re.sub(r"\*\*", "", motivo).strip()
                return motivo

    # Alternativa si no aparece "Crear incidencia".
    if tipo == "Duplicidad":
        t = normalizar(texto)
        if "RIESGO DE SOBREDOSIS" in t:
            return "Riesgo de sobredosis"
        return "Duplicidad de tratamiento"

    return "No identificado"


# --------------------------------------------------
# IMPORTANCIA ORIENTATIVA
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
# EXTRAER TEXTO DE ADVERTENCIAS
# --------------------------------------------------

def extraer_secciones(texto):
    """
    Divide el texto explicativo en apartados como
    [DIABETES], [RABDOMIOLISIS], [PANCREATITIS], etc.
    """

    patron = re.compile(
        r"-\s*\[([^\]]+)\]\s*[:.]?\s*(.*?)"
        r"(?=\s+-\s*\[[^\]]+\]|$)",
        flags=re.IGNORECASE | re.DOTALL
    )

    return [
        (normalizar(m.group(1)), re.sub(r"\s+", " ", m.group(2)).strip())
        for m in patron.finditer(texto)
    ]


def extraer_advertencia_precaucion(texto, motivo):
    secciones = extraer_secciones(texto)
    motivo_norm = normalizar(motivo)

    # Relacionar el motivo de la alerta con el apartado pertinente.
    equivalencias = {
        "DOLOR": [
            "MIALGIA",
            "RABDOMIOLISIS",
            "DOLOR OSTEOMUSCULAR"
        ],
        "DIABETES": [
            "DIABETES MELLITUS TIPO 1",
            "CETOACIDOSIS DIABETICA"
        ],
        "ANGINA DE PECHO": [
            "HIPOTENSION",
            "CARDIOPATIA ISQUEMICA"
        ],
        "CARDIOPATIA ISQUEMICA": [
            "HIPOTENSION",
            "CARDIOPATIA ISQUEMICA"
        ]
    }

    etiquetas = equivalencias.get(motivo_norm, [motivo_norm])

    for etiqueta in etiquetas:
        for titulo, contenido in secciones:
            if etiqueta in titulo:
                return contenido[:650]

    # Si no se encuentra una sección concreta, conservar
    # el texto original de esa alerta, sin mezclar otros bloques.
    return resumen_texto_original(texto)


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
    contenido = re.sub(r"\[image\]\(https?://[^)]+\)", "", contenido)
    return contenido[:650]


# --------------------------------------------------
# RESUMEN DE INTERACCIONES Y OTRAS ALERTAS
# --------------------------------------------------

def extraer_resumen(texto, tipo, motivo):
    t = normalizar(texto)

    if tipo == "Precaución":
        return extraer_advertencia_precaucion(texto, motivo)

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


# --------------------------------------------------
# ANÁLISIS DE CADA ALERTA
# --------------------------------------------------

def analizar_alerta(texto):
    tipo = detectar_tipo(texto)
    farmacos = extraer_farmacos(texto)
    motivo = detectar_motivo(texto, tipo)

    importancia = clasificar_importancia(texto, tipo)
    resumen = extraer_resumen(texto, tipo, motivo)

    if not farmacos:
        farmacos_texto = "No identificados"
    else:
        farmacos_texto = " + ".join(farmacos)

    return {
        "Tipo": tipo,
        "Fármacos implicados": farmacos_texto,
        "Motivo": motivo,
        "Importancia": importancia,
        "Resumen / advertencia": resumen,
        "Nº alertas": 1
    }


# --------------------------------------------------
# ENTRADA DE TEXTO
# --------------------------------------------------

texto_usuario = st.text_area(
    "Pega aquí el texto de NODOFARMA:",
    height=350,
    placeholder="Pega aquí una o varias alertas..."
)


# --------------------------------------------------
# ANÁLISIS
# --------------------------------------------------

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


# --------------------------------------------------
# AVISO
# --------------------------------------------------

st.divider()

st.caption(
    "La clasificación de importancia es orientativa y no corresponde "
    "a una clasificación oficial de NODOFARMA. Los resultados deben "
    "ser revisados y validados por el farmacéutico. Los resúmenes "
    "facilitan la organización de la información y no sustituyen "
    "el criterio profesional."
)
