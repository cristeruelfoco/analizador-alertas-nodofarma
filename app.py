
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

# ACCESO
if "autenticado" not in st.session_state:
    st.session_state.autenticado = False

if not st.session_state.autenticado:
    st.title("💊 Analizador de alertas NODOFARMA")
    password = st.text_input("Introduce la contraseña:", type="password")
    if st.button("Entrar"):
        if password == st.secrets["APP_PASSWORD"]:
            st.session_state.autenticado = True
            st.rerun()
        else:
            st.error("Contraseña incorrecta.")
    st.stop()


# NORMALIZACIÓN
def normalizar(texto):
    texto = unicodedata.normalize("NFD", texto)
    texto = "".join(c for c in texto if unicodedata.category(c) != "Mn")
    return texto.upper()


# PRINCIPIOS ACTIVOS Y MARCAS CONOCIDAS
MEDICAMENTOS = {
    "CITALOPRAM": ["Citalopram"],
    "APIXABAN": ["Apixabán", "Eliquis"],
    "METAMIZOL": ["Metamizol", "Nolotil"],
    "FUROSEMIDA": ["Furosemida"],
    "BISOPROLOL": ["Bisoprolol"],
    "LINAGLIPTINA": ["Linagliptina", "Trajenta"],
    "ALENDRONATO": ["Alendronato"],
    "CARBONATO DE CALCIO": ["Carbonato cálcico"],
    "PITAVASTATINA": ["Pitavastatina", "Alipza"],
    "NITROGLICERINA": ["Nitroglicerina", "Nitrofix", "Minitran"]
}


def detectar_medicamentos(texto):
    texto_norm = normalizar(texto)
    encontrados = []

    for principio, nombres in MEDICAMENTOS.items():
        if normalizar(principio) in texto_norm or any(
            normalizar(nombre) in texto_norm for nombre in nombres
        ):
            encontrados.append(principio.capitalize())

    return " + ".join(encontrados) if encontrados else "Revisar texto original"


def extraer_bloques(texto):
    patron = (
        r"(?=(?:INTERACCION|REACCION ADVERSA|"
        r"CONTRAINDICACION|PRECAUCION|DUPLICIDAD))"
    )
    return [
        b.strip()
        for b in re.split(patron, texto, flags=re.IGNORECASE)
        if b.strip()
    ]


def detectar_tipo(bloque):
    t = normalizar(bloque[:100])
    for clave, valor in [
        ("INTERACCION", "Interacción"),
        ("REACCION ADVERSA", "Reacción adversa"),
        ("CONTRAINDICACION", "Contraindicación"),
        ("PRECAUCION", "Precaución"),
        ("DUPLICIDAD", "Duplicidad")
    ]:
        if t.startswith(clave):
            return valor
    return "No identificado"


def detectar_motivo(bloque, tipo):
    # Interacciones
    if tipo == "Interacción":
        efecto = re.search(r"EFECTO\s+([^\n]+)", bloque, re.IGNORECASE)
        if efecto:
            return efecto.group(1).strip()

    # Duplicidades
    if tipo == "Duplicidad":
        riesgo = re.search(
            r"(RIESGO DE [^\n:]+(?::[^\n]+)?)",
            bloque,
            re.IGNORECASE
        )
        if riesgo:
            return riesgo.group(1).strip()

    # Motivos expresamente indicados en las alertas
    motivos = [
        "ANGINA DE PECHO",
        "CARDIOPATIA ISQUEMICA",
        "DIABETES",
        "DOLOR",
        "CIRUGIA"
    ]

    texto_norm = normalizar(bloque)
    for motivo in motivos:
        if motivo in texto_norm:
            return motivo.capitalize()

    return "Revisar motivo en alerta original"


def extraer_importancia(bloque):
    resultado = re.search(
        r"IMPORTANCIA\s*(.*?)(?=MECANISMO|REFERENCIAS|BIBLIOGRAFIA|$)",
        bloque,
        re.IGNORECASE | re.DOTALL
    )

    if resultado and resultado.group(1).strip():
        return re.sub(r"\s+", " ", resultado.group(1)).strip()[:700]

    return "No se indica un apartado de importancia específico."


def clasificar_importancia(tipo, motivo, texto):
    """
    Clasificación orientativa del programa.
    No representa una escala oficial de NODOFARMA.
    """
    t = normalizar(texto)

    if tipo == "Contraindicación":
        return "Alta (orientativa)"

    if tipo == "Duplicidad" and "SOBREDOSIS" in t:
        return "Alta (orientativa)"

    if tipo == "Interacción":
        return "Media (orientativa)"

    if tipo == "Precaución":
        return "Media (orientativa)"

    if tipo == "Reacción adversa":
        return "Media (orientativa)"

    if tipo == "Duplicidad":
        return "Media (orientativa)"

    return "No clasificada"


def extraer_resumen(bloque, tipo):
    importancia = extraer_importancia(bloque)

    if importancia != "No se indica un apartado de importancia específico.":
        resumen = importancia
    else:
        partes = re.split(
            r"Alerta Revisada|Crear incidencia",
            bloque,
            flags=re.IGNORECASE
        )
        resumen = partes[-1].strip() if len(partes) > 1 else bloque

    resumen = re.sub(r"\s+", " ", resumen).strip()

    if tipo == "Reacción adversa":
        resumen = (
            "Información de referencia sobre posibles reacciones adversas. "
            "No confirma que se hayan producido en el paciente. " + resumen
        )

    return resumen[:700] if resumen else "Revisar alerta original."


def analizar_alertas(texto):
    resultados = []

    for bloque in extraer_bloques(texto):
        tipo = detectar_tipo(bloque)

        if tipo == "No identificado":
            continue

        motivo = detectar_motivo(bloque, tipo)
        medicamentos = detectar_medicamentos(bloque)
        importancia = clasificar_importancia(tipo, motivo, bloque)
        resumen = extraer_resumen(bloque, tipo)

        resultados.append({
            "Tipo": tipo,
            "Fármacos implicados": medicamentos,
            "Motivo de la alerta": motivo,
            "Importancia": importancia,
            "Resumen de NODOFARMA": resumen,
            "Nº alertas": 1
        })

    return resultados


# INTERFAZ
st.title("💊 Analizador de alertas NODOFARMA")
st.subheader("Colegio Oficial de Farmacéuticos de Teruel")

st.write(
    "Pega las alertas copiadas de NODOFARMA. "
    "Puedes introducir varias a la vez."
)

texto = st.text_area(
    "Texto de las alertas",
    height=300,
    placeholder="Pega aquí las alertas..."
)

if st.button("Analizar alertas", type="primary"):
    if not texto.strip():
        st.warning("Pega primero las alertas.")
    else:
        resultados = analizar_alertas(texto)

        if resultados:
            st.success(f"Se han detectado {len(resultados)} alertas.")

            st.dataframe(
                resultados,
                use_container_width=True,
                hide_index=True
            )

            salida = io.StringIO()
            escritor = csv.DictWriter(
                salida,
                fieldnames=resultados[0].keys(),
                delimiter=";"
            )
            escritor.writeheader()
            escritor.writerows(resultados)

            st.download_button(
                "Descargar resultados CSV",
                data=salida.getvalue().encode("utf-8-sig"),
                file_name="analisis_alertas.csv",
                mime="text/csv"
            )

            st.warning(
                "La importancia alta, media o baja es orientativa, "
                "no oficial. Requiere revisión del farmacéutico."
            )
        else:
            st.warning(
                "No se han reconocido alertas. Revisa el texto pegado."
            )
