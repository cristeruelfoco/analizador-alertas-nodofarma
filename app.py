
import streamlit as st
import re
import csv
import io
import unicodedata
import pandas as pd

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

    password = st.text_input("Introduce la contraseña", type="password")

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


def limpiar_texto(texto):
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    texto = re.sub(
        r"\[image\]\(https?://[^)]*\)",
        "",
        texto,
        flags=re.IGNORECASE
    )
    texto = texto.replace("\\-", "-")
    texto = texto.replace("**", "")
    return texto.strip()


# ==================================================
# DICCIONARIO DE MEDICAMENTOS
# Cada principio activo se detecta una sola vez.
# ==================================================

MEDICAMENTOS = {
    "CITALOPRAM": [
        ("Citalopram", ["Citalopram"])
    ],

    "APIXABAN": [
        ("Eliquis (apixabán)", ["Eliquis"]),
        ("Apixabán", ["Apixaban", "Apixabán"])
    ],

    "METAMIZOL": [
        ("Metamizol Alter", ["Metamizol Alter"]),
        ("Nolotil (metamizol)", ["Nolotil"]),
        ("Metamizol", ["Metamizol"])
    ],

    "FUROSEMIDA": [
        ("Furosemida", ["Furosemida"])
    ],

    "BISOPROLOL": [
        ("Bisoprolol", ["Bisoprolol"])
    ],

    "LINAGLIPTINA": [
        ("Trajenta (linagliptina)", ["Trajenta"]),
        ("Linagliptina", ["Linagliptina"])
    ],

    "ALENDRONATO": [
        (
            "Ácido alendrónico Almus",
            ["Ácido alendrónico semanal Almus", "Alendronico semanal Almus"]
        ),
        (
            "Ácido alendrónico",
            ["Alendrónico, ácido", "Ácido alendrónico", "Alendronato"]
        )
    ],

    "CARBONATO DE CALCIO": [
        ("Natecal D Flas", ["Natecal D Flas"]),
        ("Natecal D", ["Natecal D"]),
        (
            "Carbonato de calcio",
            ["Calcio, carbonato", "Carbonato cálcico", "Carbonato de calcio"]
        )
    ],

    "PITAVASTATINA": [
        ("Alipza (pitavastatina)", ["Alipza"]),
        ("Pitavastatina", ["Pitavastatina"])
    ],

    "NITROGLICERINA": [
        ("Nitrofix", ["Nitrofix"]),
        ("Minitran", ["Minitran"]),
        ("Nitroglicerina", ["Nitroglicerina"])
    ]
}


def detectar_medicamentos(texto):

    texto_norm = normalizar(texto)
    encontrados = []

    for principio, opciones in MEDICAMENTOS.items():

        coincidencias = []

        for nombre_mostrar, alias in opciones:

            for nombre in alias:

                nombre_norm = normalizar(nombre)

                if nombre_norm in texto_norm:
                    coincidencias.append(
                        (len(nombre_norm), nombre_mostrar)
                    )

        # Solo se devuelve una coincidencia por principio activo.
        if coincidencias:
            coincidencias.sort(reverse=True)
            nombre_final = coincidencias[0][1]

            if nombre_final not in encontrados:
                encontrados.append(nombre_final)

    return encontrados


# ==================================================
# IDENTIFICAR ENCABEZADOS
# ==================================================

TIPOS = {
    "INTERACCION": "Interacción",
    "REACCION ADVERSA": "Reacción adversa",
    "CONTRAINDICACION": "Contraindicación",
    "PRECAUCION": "Precaución",
    "DUPLICIDAD": "Duplicidad"
}


def encontrar_encabezado(texto):

    texto_norm = normalizar(texto)

    patron = (
        r"INTERACCION|"
        r"REACCION\s+ADVERSA|"
        r"CONTRAINDICACION|"
        r"PRECAUCION|"
        r"DUPLICIDAD"
    )

    return list(re.finditer(patron, texto_norm))


def extraer_bloques(texto):

    texto = limpiar_texto(texto)
    texto = re.sub(r"\s+", " ", texto).strip()

    coincidencias = encontrar_encabezado(texto)
    posiciones = []

    for coincidencia in coincidencias:

        inicio = coincidencia.start()
        fragmento = texto[inicio:inicio + 350]

        tiene_medicamento = bool(
            detectar_medicamentos(
                fragmento.split("CREAR INCIDENCIA")[0]
            )
        )

        if (
            "CREAR INCIDENCIA" in normalizar(fragmento)
            and tiene_medicamento
        ):
            posiciones.append(inicio)

    # Eliminar posiciones repetidas.
    posiciones = sorted(set(posiciones))

    if not posiciones:
        return []

    bloques = []

    for i, inicio in enumerate(posiciones):

        if i + 1 < len(posiciones):
            final = posiciones[i + 1]
        else:
            final = len(texto)

        bloque = texto[inicio:final].strip()

        if bloque:
            bloques.append(bloque)

    return bloques


# ==================================================
# IDENTIFICAR TIPO
# ==================================================

def detectar_tipo(texto):

    texto_norm = normalizar(texto)

    for encabezado, tipo in TIPOS.items():

        if texto_norm.startswith(encabezado):
            return tipo

    return "No identificado"


# ==================================================
# EXTRAER ZONA INICIAL
# Solo contiene tipo, medicamentos y motivo.
# No se consulta el texto de la advertencia.
# ==================================================

def extraer_zona_inicial(texto):

    coincidencia = re.search(
        r"CREAR INCIDENCIA",
        texto,
        flags=re.IGNORECASE
    )

    if coincidencia:
        return texto[:coincidencia.start()]

    return texto


# ==================================================
# EXTRAER MEDICAMENTOS
# ==================================================

def extraer_farmacos(texto):

    zona = extraer_zona_inicial(texto)

    zona = re.sub(
        r"^(INTERACCION|REACCION\s+ADVERSA|"
        r"CONTRAINDICACION|PRECAUCION|DUPLICIDAD)",
        "",
        zona,
        flags=re.IGNORECASE
    )

    return detectar_medicamentos(zona)


# ==================================================
# EXTRAER MOTIVO DE LA CABECERA
# ==================================================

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
    "CONVULSIONES"
]


def detectar_motivo(texto, tipo):

    # IMPORTANTE:
    # Solo se analiza el texto anterior a CREAR INCIDENCIA.
    # Nunca se buscan motivos dentro de la advertencia larga.

    zona = extraer_zona_inicial(texto)
    zona_norm = normalizar(zona)

    encontrados = []

    for motivo in MOTIVOS:

        patron = r"\b" + re.escape(motivo) + r"\b"

        for coincidencia in re.finditer(patron, zona_norm):
            encontrados.append(
                (coincidencia.start(), motivo)
            )

    if encontrados:
        encontrados.sort(key=lambda x: x[0])
        return encontrados[-1][1].title()

    if tipo == "Duplicidad":

        if "SOBREDOSIS" in normalizar(texto):
            return "Riesgo de sobredosis"

        return "Duplicidad de tratamiento"

    return "No identificado"


# ==================================================
# TEXTO DE LA ALERTA
# ==================================================

def extraer_texto_alerta(texto):

    coincidencia = re.search(
        r"ALERTA\s+REVISADA",
        texto,
        flags=re.IGNORECASE
    )

    if coincidencia:
        return texto[coincidencia.end():].strip()

    return texto


def texto_normalizado_alerta(texto):
    return normalizar(extraer_texto_alerta(texto))


# ==================================================
# RESÚMENES BREVES
# No se copia el texto original de NODOFARMA.
# ==================================================

def extraer_resumen(texto, tipo, motivo):

    t = texto_normalizado_alerta(texto)
    motivo_norm = normalizar(motivo)

    # ----------------------------------------------
    # INTERACCIONES
    # ----------------------------------------------

    if tipo == "Interacción":

        if (
            ("CALCIO" in t or "NATECAL" in t)
            and (
                "ALENDRON" in t
                or "BISFOSFONATO" in t
            )
        ):
            return (
                "El calcio puede reducir la absorción del alendronato "
                "y disminuir su efecto terapéutico. Separar las tomas."
            )

        if "HEMORRAG" in t or "SANGRADO" in t:
            return (
                "La asociación puede aumentar el riesgo de hemorragia. "
                "Vigilar posibles signos de sangrado."
            )

        if "HIPOGLUCEM" in t and (
            "BETABLOQUE" in t or "BISOPROLOL" in t
        ):
            return (
                "Puede aumentar el riesgo de hipoglucemia y enmascarar "
                "algunos de sus síntomas."
            )

        if "HIPOGLUCEM" in t:
            return (
                "La asociación puede alterar el control glucémico "
                "y aumentar el riesgo de hipoglucemia."
            )

        if "DIURETICO" in t and (
            "AINE" in t or "METAMIZOL" in t
        ):
            return (
                "La asociación puede reducir el efecto diurético "
                "y afectar a la función renal."
            )

        if "BISFOSFONATO" in t or "ABSORCION" in t:
            return (
                "La administración conjunta puede reducir la absorción "
                "del bisfosfonato y su efecto terapéutico."
            )

        return (
            "Se ha detectado una posible interacción entre los "
            "medicamentos. Consultar el detalle en NODOFARMA."
        )

    # ----------------------------------------------
    # PRECAUCIONES
    # ----------------------------------------------

    if tipo == "Precaución":

        if (
            motivo_norm in ["ANGINA DE PECHO", "CARDIOPATIA ISQUEMICA"]
            and "HIPOTENSION" in t
        ):
            return (
                "Metamizol puede producir hipotensión. Se recomienda "
                "controlar la presión arterial en estos pacientes."
            )

        if motivo_norm == "DOLOR" and "RABDOMIOLISIS" in t:
            return (
                "Existe riesgo de daño muscular, incluida rabdomiólisis. "
                "Vigilar dolor o debilidad muscular."
            )

        if motivo_norm == "DIABETES":

            if (
                "DIABETES MELLITUS TIPO 1" in t
                or "DIABETES TIPO 1" in t
            ):
                return (
                    "La linagliptina no se espera eficaz para tratar "
                    "la diabetes mellitus tipo 1."
                )

            return (
                "La alerta señala una precaución relacionada con "
                "diabetes. Consultar las condiciones de uso en NODOFARMA."
            )

        if motivo_norm in ["ANGINA DE PECHO", "CARDIOPATIA ISQUEMICA"]:
            return (
                "Se recomienda precaución en pacientes con "
                f"{motivo.lower()}. Consultar el detalle en NODOFARMA."
            )

        if motivo_norm == "DOLOR":
            return (
                "Se ha identificado una precaución relacionada con "
                "dolor. Consultar el riesgo específico en NODOFARMA."
            )

        if "INSUFICIENCIA RENAL" in t:
            return (
                "Se advierte de precauciones en pacientes con "
                "insuficiencia renal. Consultar las condiciones de uso."
            )

        if "HEPATOTOXICIDAD" in t:
            return (
                "Se advierte de un posible riesgo de toxicidad hepática. "
                "Consultar las condiciones de vigilancia."
            )

        if "PANCREATITIS" in t:
            return (
                "Se ha descrito pancreatitis como posible riesgo "
                "asociado al medicamento."
            )

        if "HIPERSENSIBILIDAD" in t:
            return (
                "Se advierte de posibles reacciones de hipersensibilidad. "
                "Consultar el detalle en NODOFARMA."
            )

        if "MIASTENIA GRAVE" in t:
            return (
                "Se recomienda precaución en pacientes con miastenia "
                "grave por el posible empeoramiento de los síntomas."
            )

        if "NEUMONIA INTERSTICIAL" in t:
            return (
                "Se ha descrito un posible riesgo de enfermedad pulmonar "
                "intersticial. Consultar el detalle en NODOFARMA."
            )

        if "PENFIGOIDE AMPOLLOSO" in t:
            return (
                "Se ha descrito penfigoide ampolloso como posible "
                "reacción asociada al medicamento."
            )

        if "DOLOR OSTEOMUSCULAR" in t:
            return (
                "Se advierte de posibles efectos musculoesqueléticos. "
                "Consultar el detalle en NODOFARMA."
            )

        return (
            f"Precaución relacionada con {motivo.lower()}. "
            "Consultar el detalle de la alerta en NODOFARMA."
        )

    # ----------------------------------------------
    # CONTRAINDICACIONES
    # ----------------------------------------------

    if tipo == "Contraindicación":

        if (
            motivo_norm == "CIRUGIA"
            and (
                "MIOPATIA" in t
                or "RABDOMIOLISIS" in t
            )
        ):
            return (
                "Se desaconseja el uso de pitavastatina en cirugía mayor "
                "por el riesgo de miopatía y rabdomiólisis."
            )

        return (
            f"La alerta identifica una contraindicación relacionada "
            f"con {motivo.lower()}. Revisar en NODOFARMA."
        )

    # ----------------------------------------------
    # DUPLICIDADES
    # ----------------------------------------------

    if tipo == "Duplicidad":

        if "SOBREDOSIS" in t:
            return (
                "La duplicidad puede provocar una dosis total excesiva "
                "y aumentar el riesgo de sobredosis."
            )

        return (
            "Se ha detectado una posible duplicidad de tratamiento. "
            "Comprobar si la combinación es intencionada."
        )

    # ----------------------------------------------
    # REACCIONES ADVERSAS
    # ----------------------------------------------

    if tipo == "Reacción adversa":
        return (
            "La alerta recoge una posible reacción adversa. "
            "No confirma que se haya producido en el paciente."
        )

    return (
        "No se ha podido generar un resumen automático. "
        "Consultar el detalle de la alerta en NODOFARMA."
    )


# ==================================================
# IMPORTANCIA ORIENTATIVA
# ==================================================

def clasificar_importancia(texto, tipo):

    t = normalizar(texto)

    if tipo == "Contraindicación":
        return "Alta"

    if tipo == "Duplicidad" and "SOBREDOSIS" in t:
        return "Alta"

    if tipo in [
        "Interacción",
        "Precaución",
        "Reacción adversa",
        "Duplicidad"
    ]:
        return "Media"

    return "No clasificada"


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

    farmacos_texto = (
        " + ".join(farmacos)
        if farmacos
        else "No identificados"
    )

    return {
        "Tipo": tipo,
        "Fármacos implicados": farmacos_texto,
        "Motivo": motivo,
        "Importancia": importancia,
        "Resumen": resumen,
        "Nº alertas": 1
    }


# ==================================================
# COLORES PASTEL DE LAS FILAS
# ==================================================

def colorear_fila(fila):

    importancia = fila["Importancia"]

    if importancia == "Alta":
        color = "background-color: #FCE4EC"

    elif importancia == "Media":
        color = "background-color: #FFF4D6"

    elif importancia == "Baja":
        color = "background-color: #E3F2E8"

    else:
        color = ""

    return [color] * len(fila)


# ==================================================
# ENTRADA DE TEXTO
# ==================================================

texto_usuario = st.text_area(
    "Pega aquí el texto de NODOFARMA:",
    height=350,
    placeholder="Pega aquí una o varias alertas..."
)


# ==================================================
# ANALIZAR
# ==================================================

if st.button("Analizar alertas", type="primary"):

    if not texto_usuario.strip():

        st.warning("Primero debes pegar el texto de las alertas.")

    else:

        bloques = extraer_bloques(texto_usuario)

        if not bloques:

            st.warning(
                "No se han reconocido encabezados de alertas. "
                "Comprueba que has copiado el texto completo."
            )

        else:

            resultados = [
                analizar_alerta(bloque)
                for bloque in bloques
            ]

            st.success(
                f"Se han identificado {len(resultados)} alerta(s)."
            )

            st.subheader("Resultado del análisis")
st.markdown(
    """
    **Leyenda de importancia:**

    🩷 Rosa pastel: Importancia alta

    🟨 Amarillo pastel: Importancia media

    🟩 Verde pastel: Importancia baja
    """
)
            df = pd.DataFrame(resultados)

            df_estilizado = df.style.apply(
                colorear_fila,
                axis=1
            )

            st.dataframe(
                df_estilizado,
                use_container_width=True,
                hide_index=True,
                height=600,
                row_height=90,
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
                        width="small"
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

            # DESCARGA CSV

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


# ==================================================
# AVISO
# ==================================================

st.divider()

st.caption(
    "Los resúmenes y la clasificación de importancia son "
    "orientativos y se generan mediante reglas automáticas. "
    "No constituyen una clasificación oficial de NODOFARMA. "
    "El farmacéutico debe revisar cada alerta en NODOFARMA "
    "y validar la información. Esta herramienta no sustituye "
    "el criterio profesional."
)
