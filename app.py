
import streamlit as st
import re
import csv
import io

st.set_page_config(
    page_title="Analizador de alertas NODOFARMA",
    page_icon="💊",
    layout="wide"
)

# -----------------------------
# ACCESO CON CONTRASEÑA
# -----------------------------

if "autenticado" not in st.session_state:
    st.session_state.autenticado = False

if not st.session_state.autenticado:
    st.title("💊 Analizador de alertas NODOFARMA")
    password = st.text_input(
        "Introduce la contraseña de acceso:",
        type="password"
    )

    if st.button("Entrar", type="primary"):
        try:
            if password == st.secrets["APP_PASSWORD"]:
                st.session_state.autenticado = True
                st.rerun()
            else:
                st.error("Contraseña incorrecta.")
        except Exception:
            st.error("No se ha configurado correctamente la contraseña.")

    st.stop()


# -----------------------------
# FUNCIONES DE ANÁLISIS
# -----------------------------

TIPOS = {
    "INTERACCIÓN": "Interacción",
    "INTERACCION": "Interacción",
    "REACCIÓN ADVERSA": "Reacción adversa",
    "REACCION ADVERSA": "Reacción adversa",
    "CONTRAINDICACIÓN": "Contraindicación",
    "CONTRAINDICACION": "Contraindicación",
    "PRECAUCIÓN": "Precaución",
    "PRECAUCION": "Precaución",
    "DUPLICIDAD": "Duplicidad"
}

MEDICAMENTOS = [
    "citalopram", "apixaban", "apixabán",
    "metamizol", "furosemida", "bisoprolol",
    "linagliptina", "carbonato cálcico",
    "carbonato de calcio", "alendronato",
    "pitavastatina"
]

MOTIVOS_CONOCIDOS = [
    "ANGINA DE PECHO",
    "CARDIOPATIA ISQUEMICA",
    "CARDIOPATÍA ISQUÉMICA",
    "DIABETES",
    "DOLOR",
    "CIRUGIA",
    "CIRUGÍA"
]


def limpiar(texto):
    texto = texto.replace("\r", "\n")
    texto = re.sub(r"[ \t]+", " ", texto)
    texto = re.sub(r"\n{3,}", "\n\n", texto)
    return texto.strip()


def detectar_tipo(bloque):
    inicio = bloque[:100].upper()

    for clave, valor in TIPOS.items():
        if inicio.startswith(clave):
            return valor

    return "No identificado"


def detectar_medicamentos(bloque):
    encontrados = []

    for medicamento in MEDICAMENTOS:
        if re.search(
            r"\b" + re.escape(medicamento) + r"\b",
            bloque,
            re.IGNORECASE
        ):
            nombre = medicamento.capitalize()
            if nombre not in encontrados:
                encontrados.append(nombre)

    if encontrados:
        return ", ".join(encontrados)

    return "Revisar texto original"


def detectar_motivo(bloque, tipo):
    # En interacciones, el motivo suele aparecer en la línea EFECTO.
    if tipo == "Interacción":
        efecto = re.search(
            r"EFECTO\s+([^\n]+)",
            bloque,
            re.IGNORECASE
        )
        if efecto:
            return efecto.group(1).strip()

    # Buscar motivos conocidos en el texto.
    for motivo in MOTIVOS_CONOCIDOS:
        if re.search(re.escape(motivo), bloque, re.IGNORECASE):
            return motivo.capitalize()

    return "Motivo no identificado automáticamente"


def extraer_resumen(bloque, tipo, motivo):
    # En interacciones, priorizar el apartado IMPORTANCIA.
    importancia = re.search(
        r"IMPORTANCIA\s*(.*?)(?=MECANISMO|REFERENCIAS|BIBLIOGRAFÍA|$)",
        bloque,
        re.IGNORECASE | re.DOTALL
    )

    if importancia and importancia.group(1).strip():
        resumen = importancia.group(1).strip()
    else:
        # En el resto de alertas, conservar un fragmento del texto explicativo.
        partes = re.split(
            r"Alerta Revisada|Crear incidencia",
            bloque,
            flags=re.IGNORECASE
        )
        resumen = partes[-1].strip() if len(partes) > 1 else bloque

    resumen = re.sub(r"\s+", " ", resumen).strip()

    if tipo == "Reacción adversa":
        resumen = (
            "La información de referencia describe posibles reacciones "
            "adversas. No significa que se hayan producido en el paciente. "
            + resumen
        )

    if not resumen:
        return "No se ha podido extraer un resumen. Revisar alerta original."

    if len(resumen) > 650:
        resumen = resumen[:650].rsplit(" ", 1)[0] + "..."

    return resumen


def analizar_alertas(texto):
    texto = limpiar(texto)

    # Detectar el comienzo de cada alerta, incluso si aparece pegado al medicamento.
    patron = (
        r"(?=(?:INTERACCIÓN|INTERACCION|"
        r"REACCIÓN ADVERSA|REACCION ADVERSA|"
        r"CONTRAINDICACIÓN|CONTRAINDICACION|"
        r"PRECAUCIÓN|PRECAUCION|DUPLICIDAD))"
    )

    bloques = [
        b.strip()
        for b in re.split(patron, texto, flags=re.IGNORECASE)
        if b.strip()
    ]

    resultados = []

    for bloque in bloques:
        tipo = detectar_tipo(bloque)

        if tipo == "No identificado":
            continue

        motivo = detectar_motivo(bloque, tipo)
        medicamentos = detectar_medicamentos(bloque)
        resumen = extraer_resumen(bloque, tipo, motivo)

        resultados.append({
            "Tipo": tipo,
            "Motivo común": motivo,
            "Medicamentos": medicamentos,
            "Resumen": resumen,
            "Nº alertas": 1
        })

    return resultados


# -----------------------------
# INTERFAZ
# -----------------------------

st.title("💊 Analizador de alertas NODOFARMA")
st.subheader("Colegio Oficial de Farmacéuticos de Teruel")

st.write(
    "Pega el texto de las alertas de NODOFARMA. "
    "Puedes introducir varias alertas juntas."
)

texto = st.text_area(
    "Texto de las alertas",
    height=300,
    placeholder="Pega aquí el texto copiado de NODOFARMA..."
)

if st.button("Analizar alertas", type="primary"):
    if not texto.strip():
        st.warning("Primero debes pegar el texto de las alertas.")
    else:
        resultados = analizar_alertas(texto)

        if resultados:
            st.success(
                f"Se han detectado {len(resultados)} posibles alertas."
            )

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
                "Descargar resultados en CSV",
                data=salida.getvalue().encode("utf-8-sig"),
                file_name="analisis_alertas.csv",
                mime="text/csv"
            )

            with st.expander("Ver texto original"):
                st.text(texto)

            st.info(
                "Primera versión: la clasificación es automática y "
                "puede requerir revisión. No realiza valoraciones clínicas "
                "ni confirma que una reacción adversa haya ocurrido."
            )
        else:
            st.warning(
                "No se han reconocido alertas. Comprueba que has copiado "
                "el texto completo de NODOFARMA."
            )
