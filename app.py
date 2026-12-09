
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


def normalizar(texto):
    texto = unicodedata.normalize("NFD", texto)
    return "".join(
        c for c in texto
        if unicodedata.category(c) != "Mn"
    ).upper()


# MEDICAMENTOS CONOCIDOS
MEDICAMENTOS = {
    "CITALOPRAM": ["Citalopram"],
    "APIXABAN": ["Apixaban", "Apixabán", "Eliquis"],
    "METAMIZOL": ["Metamizol", "Nolotil"],
    "FUROSEMIDA": ["Furosemida"],
    "BISOPROLOL": ["Bisoprolol"],
    "LINAGLIPTINA": ["Linagliptina", "Trajenta"],
    "ALENDRONATO": ["Alendronato"],
    "CARBONATO DE CALCIO": [
        "Carbonato cálcico", "Carbonato de calcio"
    ],
    "PITAVASTATINA": ["Pitavastatina", "Alipza"],
    "NITROGLICERINA": ["Nitroglicerina", "Nitrofix", "Minitran"]
}


def detectar_medicamentos(texto):
    texto_norm = normalizar(texto)
    encontrados = []

    for principio, nombres in MEDICAMENTOS.items():
        variantes = [principio] + nombres

        if any(normalizar(nombre) in texto_norm for nombre in variantes):
            encontrados.append(principio.capitalize())

    return " + ".join(encontrados) if encontrados else "Revisar texto original"


def extraer_bloques(texto):
    patron = (
        r"(?=(?:INTERACCION|REACCION ADVERSA|"
        r"CONTRAINDICACION|PRECAUCION|DUPLICIDAD))"
    )

    bloques = re.split(patron, texto, flags=re.IGNORECASE)

    return [
        bloque.strip()
        for bloque in bloques
        if bloque.strip()
    ]


def detectar_tipo(bloque):
    t = normalizar(bloque[:500])

    tipos = [
        ("INTERACCION", "Interacción"),
        ("REACCION ADVERSA", "Reacción adversa"),
        ("CONTRAINDICACION", "Contraindicación"),
        ("PRECAUCION", "Precaución"),
        ("DUPLICIDAD", "Duplicidad")
    ]

    for clave, valor in tipos:
        if clave in t:
            return valor

    if "EFECTO" in t:
        return "Interacción"

    return "No identificado"


def detectar_motivo(bloque, tipo):
    if tipo == "Interacción":
        efecto = re.search(
            r"EFECTO\s+(.+?)(?=\s+IMPORTANCIA|\s+MECANISMO|$)",
            bloque,
            re.IGNORECASE | re.DOTALL
        )
        if efecto:
            return re.sub(r"\s+", " ", efecto.group(1)).strip()

    if tipo == "Duplicidad":
        riesgo = re.search(
            r"RIESGO DE [^\n]+",
            bloque,
            re.IGNORECASE
        )
        if riesgo:
            return riesgo.group(0).strip()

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
    resultados = re.findall(
        r"IMPORTANCIA\s*(.*?)(?=MECANISMO|REFERENCIAS|BIBLIOGRAFIA|$)",
        bloque,
        re.IGNORECASE | re.DOTALL
    )

    if resultados:
        return re.sub(
            r"\s+", " ", resultados[-1]
        ).strip()

    return ""


def clasificar_importancia(tipo, bloque):
    texto = normalizar(bloque)

    if tipo == "Contraindicación":
        return "Alta (orientativa)"

    if tipo == "Duplicidad" and "SOBREDOSIS" in texto:
        return "Alta (orientativa)"

    if tipo in ["Interacción", "Precaución", "Reacción adversa"]:
        return "Media (orientativa)"

    if tipo == "Duplicidad":
        return "Media (orientativa)"

    return "No clasificada"


def extraer_resumen(bloque, tipo, motivo):
    importancia = extraer_importancia(bloque)
    texto = normalizar(bloque)
    motivo_norm = normalizar(motivo)

    # INTERACCIONES
    if tipo == "Interacción":

        if "HEMORRAG" in texto:
            return (
                "La asociación puede aumentar el riesgo de hemorragia. "
                "Se recomienda precaución y vigilancia clínica ante "
                "posibles signos de sangrado."
            )

        if "HIPOGLUCEM" in texto:
            if "BETABLOQUE" in texto:
                return (
                    "La asociación puede aumentar el riesgo de "
                    "hipoglucemia. Además, los betabloqueantes pueden "
                    "enmascarar algunos de sus síntomas."
                )
            return (
                "La asociación puede aumentar el riesgo de "
                "hipoglucemia. Conviene prestar atención al control "
                "de la glucemia."
            )

        if "DIURETICO" in texto and (
            "AINE" in texto or "METAMIZOL" in texto
        ):
            return (
                "La asociación puede reducir el efecto diurético "
                "y antihipertensivo y afectar a la función renal."
            )

        if "BISFOSFONATO" in texto or "ABSORCION" in texto:
            return (
                "La administración conjunta puede reducir la "
                "absorción y la actividad terapéutica del bisfosfonato."
            )

        if importancia:
            frases = re.split(r"(?<=[.!?])\s+", importancia)
            resumen = " ".join(frases[:2]).strip()
            return resumen[:400]

        return "Revisar el motivo y la información de la interacción original."

    # DUPLICIDADES
    if tipo == "Duplicidad":
        if "SOBREDOSIS" in texto:
            return (
                "La duplicidad puede provocar una dosis total excesiva "
                "del medicamento y aumentar el riesgo de sobredosis."
            )

        if importancia:
            return importancia[:400]

        return "Revisar la posible duplicidad y la dosis total administrada."

    # CONTRAINDICACIONES
    if tipo == "Contraindicación":
        return (
            "NODOFARMA señala una contraindicación relacionada con "
            + motivo.lower()
            + ". Es necesario comprobar si esta circunstancia está "
            "presente en el paciente."
        )

    # PRECAUCIONES
    if tipo == "Precaución":
        return (
            "La alerta señala una precaución de uso relacionada con "
            + motivo.lower()
            + ". Conviene comprobar esta circunstancia y valorar "
            "la situación clínica."
        )

    # REACCIONES ADVERSAS
    if tipo == "Reacción adversa":
        if "DOLOR" in motivo_norm:
            return (
                "La ficha del medicamento recoge el dolor "
                "musculoesquelético como posible reacción adversa. "
                "La alerta no confirma que se haya producido "
                "en el paciente."
            )

        return (
            "La alerta recoge posibles reacciones adversas, pero "
            "no confirma que se hayan producido en el paciente. "
            + (importancia[:180] if importancia else "")
        )

    return "Revisar alerta original."


def analizar_alertas(texto):
    resultados = []

    for bloque in extraer_bloques(texto):
        tipo = detectar_tipo(bloque)

        if tipo == "No identificado":
            continue

        motivo = detectar_motivo(bloque, tipo)
        medicamentos = detectar_medicamentos(bloque)
        importancia = clasificar_importancia(tipo, bloque)
        resumen = extraer_resumen(bloque, tipo, motivo)

        resultados.append({
            "Tipo": tipo,
            "Fármacos implicados": medicamentos,
            "Motivo": motivo,
            "Importancia": importancia,
            "Resumen": resumen,
            "Nº alertas": 1
        })

    return resultados


# INTERFAZ
st.title("💊 Analizador de alertas NODOFARMA")
st.subheader("Colegio Oficial de Farmacéuticos de Teruel")

st.write(
    "Pega las alertas copiadas de NODOFARMA. "
    "Puedes introducir varias alertas a la vez."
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
            st.success(
                f"Se han detectado {len(resultados)} alertas."
            )

            st.dataframe(
                resultados,
                use_container_width=True,
                hide_index=True,
                height=600,
                row_height=120,
                column_config={
                    "Tipo": st.column_config.TextColumn(
                        width="small"
                    ),
                    "Fármacos implicados": st.column_config.TextColumn(
                        width="medium"
                    ),
                    "Motivo": st.column_config.TextColumn(
                        width="medium"
                    ),
                    "Importancia": st.column_config.TextColumn(
                        width="small"
                    ),
                    "Resumen": st.column_config.TextColumn(
                        width="large"
                    ),
                    "Nº alertas": st.column_config.NumberColumn(
                        width="small"
                    )
                }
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
                "La importancia es orientativa y no representa "
                "una clasificación oficial de NODOFARMA. "
                "Debe ser validada por el farmacéutico."
            )

        else:
            st.warning("No se han reconocido alertas.")
