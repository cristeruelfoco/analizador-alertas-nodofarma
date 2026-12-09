import html
import re
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Analizador de Alertas NODOFARMA",
    page_icon="💊",
    layout="wide",
)


def verificar_acceso():
    if "autenticado" not in st.session_state:
        st.session_state.autenticado = False

    if not st.session_state.autenticado:
        st.title("Acceso restringido - Analizador NODOFARMA")
        password_ingresada = st.text_input("Introduce la contraseña de acceso:", type="password")
        if st.button("Entrar"):
            password_correcta = st.secrets.get("APP_PASSWORD", "")
            if password_correcta and password_ingresada == password_correcta:
                st.session_state.autenticado = True
                st.rerun()
            else:
                st.error("Contraseña incorrecta.")
        st.stop()


verificar_acceso()

st.markdown(
    """
    <style>
        .tabla-nodofarma {
            width: 100%;
            border-collapse: collapse;
            font-family: sans-serif;
            font-size: 14px;
            margin-top: 8px;
            margin-bottom: 14px;
            table-layout: fixed;
        }
        .tabla-nodofarma th {
            background-color: #2c3e50;
            color: white;
            text-align: left;
            padding: 10px 12px;
            border: 1px solid #ddd;
        }
        .tabla-nodofarma td {
            padding: 10px 12px;
            border: 1px solid #ccc;
            vertical-align: top;
            white-space: normal !important;
            text-overflow: clip !important;
            overflow: visible !important;
            overflow-wrap: break-word;
            word-break: break-word;
            color: #1f2937;
        }
        .fila-importante {
            background-color: #FADBD8;
        }
        .fila-media {
            background-color: #FCF3CF;
        }
        .fila-sin-importancia {
            background-color: #D4EFDF;
        }
        .leyenda-container {
            display: flex;
            flex-wrap: wrap;
            gap: 20px;
            align-items: center;
            margin-bottom: 12px;
            padding: 10px 14px;
            background-color: #f8f9fa;
            border-radius: 6px;
            border: 1px solid #e5e7eb;
            font-size: 14px;
        }
        .caja-color {
            display: inline-block;
            width: 16px;
            height: 16px;
            border-radius: 3px;
            margin-right: 6px;
            vertical-align: middle;
            border: 1px solid #9ca3af;
        }
        .badge-farmaco {
            display: inline-block;
            padding: 2px 7px;
            margin: 2px 2px;
            border-radius: 5px;
            font-size: 13px;
            font-weight: 500;
            border: 1px solid rgba(0, 0, 0, 0.14);
            color: #111827;
        }
        .tarjeta-derivacion {
            background-color: #FFF5F5;
            border-left: 5px solid #C0392B;
            padding: 12px 16px;
            border-radius: 6px;
            margin-bottom: 10px;
            color: #1f2937;
        }
        .tarjeta-seguimiento {
            background-color: #FEF9E7;
            border-left: 5px solid #D4AC0D;
            padding: 12px 16px;
            border-radius: 6px;
            margin-bottom: 10px;
            color: #1f2937;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

PATRON_INICIO_ALERTA = re.compile(
    r"(?:^|\n)[ \t]*(?:image|img|icono|icon)?[ \t]*"
    r"(INTERACCI[ÓO]N|CONTRAINDICACI[ÓO]N|PRECAUCI[ÓO]N|REACCI[ÓO]N\s+ADVERSA|DUPLICIDAD)",
    re.IGNORECASE,
)

FORMAS_FARMACEUTICAS = (
    r"COMPRIMIDOS\s+RECUBIERTOS(?:\s+CON\s+PELICULA)?|"
    r"COMPRIMIDOS\s+BUCODISPERSABLES|"
    r"COMPRIMIDOS\s+EFERVESCENTES|"
    r"COMPRIMIDOS\s+MASTICABLES|"
    r"COMPRIMIDOS\s+DISPERSABLES|"
    r"COMPRIMIDOS\s+LIBERACION\s+PROLONGADA|"
    r"COMPRIMIDOS|"
    r"CAPSULAS\s+DURAS|"
    r"CAPSULAS\s+BLANDAS|"
    r"CAPSULAS\s+GASTRORRESISTENTES|"
    r"CAPSULAS|"
    r"SOBRES\s+MONODOSIS|"
    r"SOBRES|"
    r"SOLUCION\s+ORAL|"
    r"SOLUCION\s+INYECTABLE|"
    r"SUSPENSION\s+ORAL|"
    r"GOTAS\s+ORALES|"
    r"PARCHES\s+TRANSDERMICOS|"
    r"INHALADOR|"
    r"COLIRIO|"
    r"POMADA|"
    r"CREMA|"
    r"GEL|"
    r"JARABE"
)

PATRON_CORTE_FORMA = re.compile(rf"({FORMAS_FARMACEUTICAS})(?=[A-ZÁÉÍÓÚÑ0-9])")

PATRON_COLORES_MULTI = ["#D6EAF8", "#E8DAEF"]
ORDEN_TIPOS = ["Interacción", "Contraindicación", "Precaución", "Reacción adversa", "Duplicidad"]


def formatear_farmacos_html(cadena_farmacos: str) -> str:
    partes = [p.strip() for p in cadena_farmacos.split(" + ") if p.strip()]
    if not partes:
        return html.escape(cadena_farmacos)

    if len(partes) == 1:
        return html.escape(partes[0])

    badges = []
    for idx, farmaco in enumerate(partes):
        color = PATRON_COLORES_MULTI[idx % len(PATRON_COLORES_MULTI)]
        badges.append(
            f'<span class="badge-farmaco" style="background-color: {color};">{html.escape(farmaco)}</span>'
        )
    return ' <span style="font-weight:bold;">+</span> '.join(badges)


def sin_tildes(texto: str) -> str:
    return (
        texto.lower()
        .replace("á", "a")
        .replace("é", "e")
        .replace("í", "i")
        .replace("ó", "o")
        .replace("ú", "u")
        .replace("ü", "u")
    )


def limpiar_ruido_interfaz(texto: str) -> str:
    limpio = re.sub(r"Crear\s+incidencia", " ", texto, flags=re.IGNORECASE)
    limpio = re.sub(r"Alerta\s+Revisada", " ", limpio, flags=re.IGNORECASE)
    limpio = re.sub(r"\s+", " ", limpio).strip()
    return limpio


def normalizar_tipo(tipo_raw: str) -> str:
    t = tipo_raw.upper().strip()
    if "INTERACCI" in t:
        return "Interacción"
    if "CONTRAINDICACI" in t:
        return "Contraindicación"
    if "PRECAUCI" in t:
        return "Precaución"
    if "REACCI" in t:
        return "Reacción adversa"
    if "DUPLICIDAD" in t:
        return "Duplicidad"
    return tipo_raw.capitalize()


def extraer_bloques(texto_completo: str) -> list:
    texto = texto_completo.replace("\r\n", "\n").replace("\r", "\n").strip()
    coincidencias = list(PATRON_INICIO_ALERTA.finditer(texto))
    if not coincidencias:
        return []

    bloques = []
    for i, match in enumerate(coincidencias):
        inicio = match.start(1)
        fin = coincidencias[i + 1].start() if i + 1 < len(coincidencias) else len(texto)
        bloque_texto = texto[inicio:fin].strip()
        tipo_detectado = normalizar_tipo(match.group(1))
        bloques.append((tipo_detectado, bloque_texto))
    return bloques


def separar_elementos_pegados(cadena_encabezado: str) -> list:
    marcada = PATRON_CORTE_FORMA.sub(r"\1|||", cadena_encabezado)
    elementos = []
    for parte in marcada.split("|||"):
        limpia = limpiar_ruido_interfaz(parte).strip(" -•\t\n")
        if limpia:
            elementos.append(limpia)
    return elementos


def sintetizar_con_motivo(seccion_limpia: str, motivo: str) -> str:
    oraciones = [o.strip(" .:-") for o in re.split(r"(?<=[.!?])\s+", seccion_limpia) if o.strip(" .:-")]
    if not oraciones:
        return f"Precaución relacionada con {motivo.lower()}."

    cuerpo_oraciones = oraciones[1:] if len(oraciones) > 1 and len(oraciones[0]) < 35 else oraciones
    texto_util = " ".join(cuerpo_oraciones[:2]).strip(" .")

    texto_util = re.sub(
        r"^(?:La\s+administraci[óo]n\s+de\s+[^,]+?,\s*especial?mente\s+por\s+v[íi]a\s+parenteral,\s*|"
        r"Tampoco\s+se\s+aconseja\s+usar\s+[^,]+?en\s+pacientes\s+con\s+|"
        r"Se\s+recomienda\s+[^,]+?,\s*)",
        "",
        texto_util,
        flags=re.IGNORECASE,
    ).strip(" .")

    t_norm = sin_tildes(texto_util)
    m_norm = sin_tildes(motivo)
    if "hipotension" in t_norm and ("angina" in m_norm or "isquem" in m_norm or "isquem" in t_norm):
        return f"Posible hipotensión e inestabilidad circulatoria; vigilar en {motivo.lower()}."

    if "miopatia" in t_norm and ("cirug" in m_norm or "cirug" in t_norm):
        return "Riesgo de miopatía y posterior insuficiencia renal en cuadros graves o agudos como cirugía mayor."

    if len(texto_util) > 170:
        texto_util = re.split(r",\s*tales\s+como\b", texto_util, maxsplit=1, flags=re.IGNORECASE)[0].strip(" .")

    if not texto_util:
        return f"Precaución relacionada con {motivo.lower()}."

    return texto_util[0].upper() + texto_util[1:] + "."


def extraer_resumen_del_texto(tipo: str, motivo: str, cuerpo: str) -> str:
    cuerpo_limpio = limpiar_ruido_interfaz(cuerpo)

    bloques_imp = re.findall(
        r"\bIMPORTANCIA\b\s*(.*?)(?=\s*\b(?:IMPORTANCIA|MECANISMO|EVIDENCIAS|REFERENCIAS)\b|$)",
        cuerpo_limpio,
        re.IGNORECASE,
    )
    if bloques_imp:
        elegido = bloques_imp[-1].strip(" .:-") if len(bloques_imp) > 1 else bloques_imp[0].strip(" .:-")
        if len(bloques_imp) == 1:
            oraciones = re.split(r"(?<=[.!?])\s+", elegido)
            elegido = oraciones[0].strip(" .:-")
        if elegido:
            return elegido + ("." if not elegido.endswith(".") else "")

    secciones_raw = [s.strip(" .:-") for s in re.split(r"\s+-\s+", " " + cuerpo_limpio) if s.strip()]
    secciones = [re.sub(r"\[([^\]]+)\]", r"\1", s) for s in secciones_raw]

    if motivo and len(motivo) > 2:
        m_norm = sin_tildes(motivo)
        palabras_clave = [
            re.sub(r"[^a-z]", "", sin_tildes(p))
            for p in motivo.split()
            if len(re.sub(r"[^a-z]", "", sin_tildes(p))) >= 4
        ]
        claves_busqueda = list(palabras_clave)
        if "angina" in m_norm:
            claves_busqueda.extend(["hipotension", "isquem"])

        for clave in claves_busqueda:
            for sec in secciones:
                if clave and clave in sin_tildes(sec):
                    return sintetizar_con_motivo(sec, motivo)

    if secciones:
        return sintetizar_con_motivo(secciones[0], motivo)

    return f"Alerta de {tipo.lower()} por {motivo.lower()}."


def determinar_grado_alerta(tipo: str, motivo: str, cuerpo: str) -> str:
    m_low = sin_tildes(motivo)
    c_low = sin_tildes(cuerpo)

    if tipo == "Contraindicación":
        return "Importante"

    if tipo == "Reacción adversa":
        if any(p in c_low for p in ["grave", "anafilax", "hemorrag", "rabdomiolisis", "agranulocitosis"]):
            return "Importante"
        return "Sin importancia"

    if tipo == "Interacción":
        if any(p in m_low + " " + c_low for p in ["anticoagulant", "antitrombot", "hemorrag", "grave", "evitar"]):
            return "Importante"
        if any(p in c_low for p in ["sin significacion", "poco significativo", "leve"]):
            return "Sin importancia"
        return "Media"

    if tipo == "Duplicidad":
        return "Media"

    if any(p in m_low for p in ["cirugia", "embarazo", "insuficiencia renal grave", "insuficiencia hepatica grave"]):
        return "Importante"

    return "Media"


def evaluar_derivacion(row: pd.Series) -> tuple[str, str, str]:
    """
    Devuelve (nivel, destino, orientacion) de forma objetiva a partir de los campos extraídos.
    niveles: 'derivar_medico' | 'seguimiento_profesional' | 'revision_mostrador'
    """
    tipo = str(row["Tipo de alerta"])
    grado = str(row["Grado"])
    motivo = str(row["Motivo"])
    resumen = str(row["Resumen del motivo"])
    texto_ref = sin_tildes(f"{motivo} {resumen}")

    urgente_clinico = any(
        k in texto_ref
        for k in [
            "hemorrag",
            "anafilax",
            "rabdomiolisis",
            "agranulocitosis",
            "insuficiencia renal",
            "insuficiencia hepatica",
            "isquem",
            "angina",
            "arritmi",
            "qt",
            "embarazo",
            "cirug",
            "evitar",
        ]
    )

    if tipo == "Contraindicación" or (grado == "Importante" and urgente_clinico):
        return (
            "derivar_medico",
            "Derivación / consulta médica",
            "Valoración médica antes de dispensar o continuar: consta contraindicación o riesgo clínico relevante en el texto de la alerta.",
        )

    if grado == "Importante" or tipo == "Interacción":
        return (
            "derivar_medico",
            "Valoración médica o seguimiento farmacoterapéutico",
            "Revisar contexto clínico y pauta con el paciente o consultar con el médico si hay riesgo de pérdida de eficacia o efecto adverso relevante.",
        )

    if tipo == "Duplicidad" or grado == "Media":
        return (
            "seguimiento_profesional",
            "Revisión farmacéutica / consulta médica programada",
            "Comprobar en dispensación si existe duplicidad real, horario de tomas o síntomas asociados para valorar revisión con el médico.",
        )

    return (
        "revision_mostrador",
        "Consejo y vigilancia en mostrador",
        "Informar al paciente en dispensación y vigilar aparición de molestias habituales.",
    )


def analizar_bloque(tipo: str, bloque_texto: str) -> dict:
    partes_corte = re.split(r"Crear\s+incidencia|Alerta\s+Revisada", bloque_texto, maxsplit=1, flags=re.IGNORECASE)
    zona_superior = partes_corte[0]
    zona_inferior = partes_corte[1] if len(partes_corte) > 1 else ""

    zona_superior = re.sub(
        r"^(?:INTERACCI[ÓO]N|CONTRAINDICACI[ÓO]N|PRECAUCI[ÓO]N|REACCI[ÓO]N\s+ADVERSA|DUPLICIDAD)\s*",
        "",
        zona_superior,
        count=1,
        flags=re.IGNORECASE,
    ).strip()

    elementos = []
    for linea in zona_superior.split("\n"):
        if linea.strip():
            elementos.extend(separar_elementos_pegados(linea.strip()))

    if tipo in ["Interacción", "Duplicidad"]:
        farmacos = " + ".join(elementos) if elementos else "No especificado"
        if tipo == "Interacción":
            match_efecto = re.search(
                r"\bEFECTO\b\s*(.*?)\s*\bIMPORTANCIA\b",
                zona_inferior,
                re.IGNORECASE | re.DOTALL,
            )
            if match_efecto and match_efecto.group(1).strip():
                motivo = limpiar_ruido_interfaz(match_efecto.group(1)).strip(" :-")
            else:
                motivo = "Interacción farmacológica"
        else:
            motivo = "Posible duplicidad terapéutica"
    else:
        if len(elementos) >= 2:
            motivo = elementos[-1]
            farmacos = " + ".join(elementos[:-1])
        elif len(elementos) == 1:
            farmacos = elementos[0]
            motivo = "Revisar detalle de la alerta"
        else:
            farmacos = "No especificado"
            motivo = "No especificado"

    motivo_limpio = limpiar_ruido_interfaz(motivo)
    motivo_formateado = motivo_limpio.capitalize() if motivo_limpio.isupper() else motivo_limpio
    grado = determinar_grado_alerta(tipo, motivo_formateado, zona_inferior)
    resumen = extraer_resumen_del_texto(tipo, motivo_formateado, zona_inferior)

    return {
        "Tipo de alerta": tipo,
        "Fármacos implicados": limpiar_ruido_interfaz(farmacos),
        "Motivo": motivo_formateado,
        "Grado": grado,
        "Resumen del motivo": resumen,
        "Nº alertas": 1,
    }


def renderizar_tabla_grupo(sub_df: pd.DataFrame) -> str:
    columnas_visibles = list(sub_df.columns)
    filas_html = []
    for _, row in sub_df.iterrows():
        grado_val = str(row["Grado"]).lower()
        if "importante" in grado_val and "sin" not in grado_val:
            clase_fila = "fila-importante"
        elif "sin importancia" in grado_val:
            clase_fila = "fila-sin-importancia"
        else:
            clase_fila = "fila-media"

        celdas = []
        for col in columnas_visibles:
            valor = str(row[col])
            if col == "Fármacos implicados":
                celdas.append(f"<td>{formatear_farmacos_html(valor)}</td>")
            else:
                celdas.append(f"<td>{html.escape(valor)}</td>")

        filas_html.append(f'<tr class="{clase_fila}">{"".join(celdas)}</tr>')

    cabeceras_html = "".join(f"<th>{html.escape(col)}</th>" for col in columnas_visibles)
    return f"""
    <table class="tabla-nodofarma">
        <thead>
            <tr>{cabeceras_html}</tr>
        </thead>
        <tbody>
            {"".join(filas_html)}
        </tbody>
    </table>
    """


st.title("💊 Analizador de Alertas NODOFARMA")
st.markdown("Pega directamente las alertas copiadas desde **NODOFARMA Asistencial** para revisarlas agrupadas por tipo.")

texto_usuario = st.text_area(
    "Pega aquí el texto de las alertas:",
    height=220,
    placeholder="Pega aquí una o varias alertas copiadas directamente de NODOFARMA...",
)

if st.button("Analizar alertas", type="primary"):
    if not texto_usuario.strip():
        st.warning("Por favor, pega el texto de al menos una alerta antes de analizar.")
    else:
        bloques = extraer_bloques(texto_usuario)

        if not bloques:
            st.error(
                "No se han podido separar las alertas. Revisa que el texto pegado incluya "
                "los encabezados de NODOFARMA (INTERACCIÓN, CONTRAINDICACIÓN, PRECAUCIÓN, REACCIÓN ADVERSA o DUPLICIDAD)."
            )
        else:
            resultados = [analizar_bloque(tipo, b_texto) for tipo, b_texto in bloques]
            df = pd.DataFrame(resultados)

            st.success(f"Alertas generadas: **{len(df)}**")

            st.markdown(
                """
                <div class="leyenda-container">
                    <strong>Leyenda de colores:</strong>
                    <span><span class="caja-color" style="background-color: #FADBD8;"></span>Alerta importante</span>
                    <span><span class="caja-color" style="background-color: #FCF3CF;"></span>Alerta media</span>
                    <span><span class="caja-color" style="background-color: #D4EFDF;"></span>Alerta sin importancia</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

            tipos_presentes = [t for t in ORDEN_TIPOS if (df["Tipo de alerta"] == t).any()]
            otros_tipos = [t for t in df["Tipo de alerta"].unique() if t not in ORDEN_TIPOS]

            for tipo_grupo in tipos_presentes + otros_tipos:
                sub_df = df[df["Tipo de alerta"] == tipo_grupo]
                total_grupo = int(sub_df["Nº alertas"].sum())
                titulo_exp = f"{tipo_grupo} ({total_grupo})"
                with st.expander(titulo_exp, expanded=True):
                    st.markdown(renderizar_tabla_grupo(sub_df), unsafe_allow_html=True)

            # Bloque de alertas más relevantes y orientación de derivación
            st.markdown("---")
            st.subheader("🩺 Alertas más relevantes y valoración de derivación")
            st.caption(
                "Priorización orientativa basada en el tipo, grado y resumen extraído de cada alerta; "
                "el criterio clínico final corresponde al farmacéutico en la dispensación."
            )

            prioritarias_medico = []
            seguimiento_prof = []

            for _, fila in df.iterrows():
                nivel, destino, orientacion = evaluar_derivacion(fila)
                item = {
                    "tipo": str(fila["Tipo de alerta"]),
                    "farmacos": str(fila["Fármacos implicados"]),
                    "motivo": str(fila["Motivo"]),
                    "grado": str(fila["Grado"]),
                    "resumen": str(fila["Resumen del motivo"]),
                    "destino": destino,
                    "orientacion": orientacion,
                }
                if nivel == "derivar_medico":
                    prioritarias_medico.append(item)
                elif nivel == "seguimiento_profesional":
                    seguimiento_prof.append(item)

            if prioritarias_medico:
                st.markdown("**Prioritarias para valoración / derivación médica o revisión clínica**")
                for it in prioritarias_medico:
                    st.markdown(
                        f"""
                        <div class="tarjeta-derivacion">
                            <div><strong>{html.escape(it["tipo"])}</strong> · <em>Grado: {html.escape(it["grado"])}</em> · <strong>{html.escape(it["destino"])}</strong></div>
                            <div><strong>Fármacos / Motivo:</strong> {html.escape(it["farmacos"])} — {html.escape(it["motivo"])}</div>
                            <div><strong>Resumen:</strong> {html.escape(it["resumen"])}</div>
                            <div><small>{html.escape(it["orientacion"])}</small></div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
            else:
                st.info("No se han detectado alertas de derivación médica prioritaria según los criterios de esta tanda.")

            if seguimiento_prof:
                with st.expander(f"Revisión o seguimiento profesional ({len(seguimiento_prof)})", expanded=False):
                    for it in seguimiento_prof:
                        st.markdown(
                            f"""
                            <div class="tarjeta-seguimiento">
                                <div><strong>{html.escape(it["tipo"])}</strong> · <em>Grado: {html.escape(it["grado"])}</em> · <strong>{html.escape(it["destino"])}</strong></div>
                                <div><strong>Fármacos / Motivo:</strong> {html.escape(it["farmacos"])} — {html.escape(it["motivo"])}</div>
                                <div><strong>Resumen:</strong> {html.escape(it["resumen"])}</div>
                                <div><small>{html.escape(it["orientacion"])}</small></div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )

            csv_data = df.to_csv(index=False, sep=";").encode("utf-8-sig")
            st.download_button(
                label="📥 Descargar tabla en CSV",
                data=csv_data,
                file_name="alertas_nodofarma.csv",
                mime="text/csv",
            )
