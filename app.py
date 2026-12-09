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

if "df_alertas" not in st.session_state:
    st.session_state.df_alertas = None
if "vista_activa" not in st.session_state:
    st.session_state.vista_activa = "alertas"
if "filtro_grado" not in st.session_state:
    st.session_state.filtro_grado = "Todas"
if "texto_alerta_input" not in st.session_state:
    st.session_state.texto_alerta_input = ""
if "alerta_derivacion_idx" not in st.session_state:
    st.session_state.alerta_derivacion_idx = None

st.markdown(
    """
    <style>
        .fila-alerta-box {
            padding: 10px 12px;
            border-radius: 6px;
            border: 1px solid #ccc;
            margin-bottom: 8px;
            color: #1f2937;
            font-size: 14px;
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
        .cabecera-grupo-tabla {
            background-color: #2c3e50;
            color: #ffffff;
            padding: 8px 12px;
            border-radius: 6px;
            font-weight: 600;
            font-size: 14px;
            margin-bottom: 8px;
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
            background-color: #EBF5FB;
            border-left: 5px solid #2471A3;
            padding: 12px 16px;
            border-radius: 6px;
            margin-bottom: 10px;
            color: #1f2937;
        }
        .tarjeta-prmrnm {
            background-color: #EAFAF1;
            border-left: 5px solid #1E8449;
            padding: 12px 16px;
            border-radius: 6px;
            margin-bottom: 10px;
            color: #1f2937;
        }

        /* Colores de los 3 botones principales de navegación */
        div[data-testid="stHorizontalBlock"] > div:nth-child(1) button {
            background-color: #C0392B !important;
            color: #FFFFFF !important;
            border: 1px solid #A93226 !important;
            font-weight: 600;
        }
        div[data-testid="stHorizontalBlock"] > div:nth-child(1) button:hover {
            background-color: #A93226 !important;
            color: #FFFFFF !important;
        }

        div[data-testid="stHorizontalBlock"] > div:nth-child(2) button {
            background-color: #1E8449 !important;
            color: #FFFFFF !important;
            border: 1px solid #196F3D !important;
            font-weight: 600;
        }
        div[data-testid="stHorizontalBlock"] > div:nth-child(2) button:hover {
            background-color: #196F3D !important;
            color: #FFFFFF !important;
        }

        div[data-testid="stHorizontalBlock"] > div:nth-child(3) button {
            background-color: #2471A3 !important;
            color: #FFFFFF !important;
            border: 1px solid #1F618D !important;
            font-weight: 600;
        }
        div[data-testid="stHorizontalBlock"] > div:nth-child(3) button:hover {
            background-color: #1F618D !important;
            color: #FFFFFF !important;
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


def es_de_mucha_importancia(row: pd.Series) -> tuple[bool, str]:
    tipo = str(row["Tipo de alerta"])
    grado = str(row["Grado"])
    motivo = str(row["Motivo"])
    resumen = str(row["Resumen del motivo"])
    texto_ref = sin_tildes(f"{motivo} {resumen}")

    impacto_alto = any(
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
            "perdida de la actividad",
            "toxicidad",
        ]
    )

    if tipo == "Contraindicación":
        return (
            True,
            "Contraindicación registrada: consultar con el médico o revisar el contexto clínico antes de dispensar.",
        )

    if grado == "Importante" and impacto_alto:
        return (
            True,
            "Alerta de importancia alta con impacto clínico relevante: valorar derivación o consulta médica.",
        )

    return (False, "")


def clasificar_prm_rnm(row: pd.Series) -> tuple[str, str, str]:
    tipo = str(row["Tipo de alerta"])
    resumen = str(row["Resumen del motivo"])
    texto = sin_tildes(f"{tipo} {row['Motivo']} {resumen}")

    if tipo == "Reacción adversa":
        return (
            "RNM · Inseguridad (resultado clínico)",
            "Posible efecto adverso asociado al medicamento según el texto de la alerta; confirmar si hay síntomas en el paciente.",
            "Confirmar tolerancia clínica y valorar seguimiento o consulta médica si existen síntomas.",
        )

    if tipo == "Duplicidad":
        return (
            "PRM · Duplicidad / Uso inadecuado",
            "Alerta de duplicidad detectada en el encabezado; comprobar si el paciente toma ambos medicamentos a la vez.",
            "Revisar pauta activa con el paciente y valorar conciliación o revisión médica.",
        )

    if tipo == "Contraindicación":
        return (
            "PRM · Contraindicación / Seguridad",
            resumen,
            "Verificar situación clínica del paciente y consultar con el médico antes de dispensar.",
        )

    if tipo == "Interacción":
        inefectividad = any(
            k in texto
            for k in ["reduccion", "descens", "perdida de la actividad", "disminu", "menor eficacia", "subterapeutic"]
        )
        seguridad = any(
            k in texto
            for k in ["hemorrag", "toxic", "arritmi", "hipotension", "miopatia", "aumento de los niveles", "potencia"]
        )
        if inefectividad and not seguridad:
            return (
                "RNM · Inefectividad potencial (vía interacción)",
                resumen,
                "Revisar posología, separación de tomas o pauta con el paciente/médico.",
            )
        if seguridad:
            return (
                "RNM · Inseguridad potencial (vía interacción)",
                resumen,
                "Vigilar signos de toxicidad o efecto adverso y valorar consulta médica si procede.",
            )
        return (
            "PRM · Interacción farmacológica",
            resumen,
            "Valorar relevancia clínica en el contexto del paciente y pauta de administración.",
        )

    if any(k in texto for k in ["reduccion", "perdida", "eficacia", "insuficiente"]):
        return (
            "RNM · Inefectividad potencial (precaución)",
            resumen,
            "Revisar condiciones de uso y adherencia; consultar si precisa ajuste.",
        )

    return (
        "PRM · Precaución / Condición clínica",
        resumen,
        "Comprobar el factor de precaución indicado en la alerta y vigilar evolución clínica.",
    )


def redactar_documento_medico(fila: pd.Series, observaciones_extra: str = "") -> str:
    tipo = str(fila["Tipo de alerta"])
    farmacos = str(fila["Fármacos implicados"])
    motivo = str(fila["Motivo"])
    grado = str(fila["Grado"])
    resumen = str(fila["Resumen del motivo"])

    texto = (
        f"DERIVACIÓN / CONSULTA MÉDICA — OFICINA DE FARMACIA\n"
        f"====================================================\n"
        f"Tipo de alerta: {tipo} (Grado: {grado})\n"
        f"Fármacos / Elementos implicados: {farmacos}\n"
        f"Motivo / Efecto detectado: {motivo}\n\n"
        f"Resumen clínico:\n"
        f"{resumen}\n\n"
        f"Solicitud de valoración:\n"
        f"Se remite esta {tipo.lower()} detectada durante la revisión de dispensación "
        f"para su valoración clínica y posible ajuste de tratamiento o seguimiento.\n"
    )
    if observaciones_extra.strip():
        texto += f"\nObservaciones de farmacia:\n{observaciones_extra.strip()}\n"
    return texto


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


def clase_fila_por_grado(grado_texto: str) -> str:
    grado_val = str(grado_texto).lower()
    if "importante" in grado_val and "sin" not in grado_val:
        return "fila-importante"
    if "sin importancia" in grado_val:
        return "fila-sin-importancia"
    return "fila-media"


def renderizar_grupo_con_botones(sub_df: pd.DataFrame, clave_contexto: str):
    st.markdown(
        '<div class="cabecera-grupo-tabla">Fármacos implicados · Motivo · Grado · Resumen · Derivación</div>',
        unsafe_allow_html=True,
    )
    for idx_original, row in sub_df.iterrows():
        clase_fila = clase_fila_por_grado(str(row["Grado"]))
        farmacos_html = formatear_farmacos_html(str(row["Fármacos implicados"]))
        motivo_esc = html.escape(str(row["Motivo"]))
        grado_esc = html.escape(str(row["Grado"]))
        resumen_esc = html.escape(str(row["Resumen del motivo"]))

        col_info, col_btn = st.columns([5.2, 1.1])
        with col_info:
            st.markdown(
                f"""
                <div class="fila-alerta-box {clase_fila}">
                    <div><strong>Fármacos:</strong> {farmacos_html}</div>
                    <div><strong>Motivo:</strong> {motivo_esc} · <strong>Grado:</strong> {grado_esc}</div>
                    <div><strong>Resumen:</strong> {resumen_esc}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        with col_btn:
            if st.button(
                "📄 Derivación médico",
                key=f"btn_deriv_{clave_contexto}_{idx_original}",
                use_container_width=True,
            ):
                st.session_state.alerta_derivacion_idx = int(idx_original)


def renderizar_panel_derivacion_activa(df_completo: pd.DataFrame):
    idx_sel = st.session_state.alerta_derivacion_idx
    if idx_sel is None or idx_sel not in df_completo.index:
        return

    fila_sel = df_completo.loc[idx_sel]
    st.markdown("---")
    st.subheader(f"📄 Documento de derivación al médico — Alerta #{int(idx_sel) + 1}")
    st.caption(
        f"{fila_sel['Tipo de alerta']} · {fila_sel['Fármacos implicados']} · Grado: {fila_sel['Grado']}"
    )

    obs_extra = st.text_input(
        "Observaciones adicionales para el médico (opcional):",
        placeholder="Ej. Paciente refiere síntomas, consulta previa, duda de pauta...",
        key=f"obs_deriv_alerta_{idx_sel}",
    )

    borrador_doc = st.text_area(
        "Texto del documento (puedes editarlo antes de descargar):",
        value=redactar_documento_medico(fila_sel, obs_extra),
        height=230,
        key=f"area_deriv_alerta_{idx_sel}",
    )

    nombre_base = (
        re.sub(r"[^a-zA-Z0-9_-]+", "_", str(fila_sel["Fármacos implicados"]))[:40].strip("_")
        or f"alerta_{int(idx_sel) + 1}"
    )

    c1, c2, c3, _ = st.columns([1.4, 1.4, 1.1, 2.1])
    with c1:
        st.download_button(
            label="📥 Descargar (.txt)",
            data=borrador_doc.encode("utf-8-sig"),
            file_name=f"derivacion_medico_{nombre_base}.txt",
            mime="text/plain",
            key=f"dl_deriv_txt_{idx_sel}",
        )
    with c2:
        st.download_button(
            label="📥 Descargar (.md)",
            data=borrador_doc.encode("utf-8-sig"),
            file_name=f"derivacion_medico_{nombre_base}.md",
            mime="text/markdown",
            key=f"dl_deriv_md_{idx_sel}",
        )
    with c3:
        if st.button("Cerrar panel", key=f"cerrar_deriv_{idx_sel}", use_container_width=True):
            st.session_state.alerta_derivacion_idx = None
            st.rerun()


def asegurar_datos_analizados(texto_raw: str) -> bool:
    if texto_raw.strip():
        bloques = extraer_bloques(texto_raw)
        if not bloques:
            st.error(
                "No se han podido separar las alertas. Revisa que el texto pegado incluya "
                "los encabezados de NODOFARMA (INTERACCIÓN, CONTRAINDICACIÓN, PRECAUCIÓN, REACCIÓN ADVERSA o DUPLICIDAD)."
            )
            return False
        resultados = [analizar_bloque(tipo, b_texto) for tipo, b_texto in bloques]
        st.session_state.df_alertas = pd.DataFrame(resultados)
        st.session_state.alerta_derivacion_idx = None
        return True

    if st.session_state.df_alertas is None or st.session_state.df_alertas.empty:
        st.warning("Primero pega y analiza alertas para poder usar esta vista.")
        return False

    return True


def limpiar_todo():
    st.session_state.texto_alerta_input = ""
    st.session_state.df_alertas = None
    st.session_state.vista_activa = "alertas"
    st.session_state.filtro_grado = "Todas"
    st.session_state.alerta_derivacion_idx = None


st.title("💊 Analizador de Alertas NODOFARMA")
st.markdown("Pega directamente las alertas copiadas desde **NODOFARMA Asistencial** para revisarlas agrupadas por tipo.")

texto_usuario = st.text_area(
    "Pega aquí el texto de las alertas:",
    height=220,
    key="texto_alerta_input",
    placeholder="Pega aquí una o varias alertas copiadas directamente de NODOFARMA...",
)

col_btn1, col_btn2, col_btn3, col_btn4, _ = st.columns([1.3, 1.3, 1.5, 1.0, 0.9])
with col_btn1:
    pulsado_analizar = st.button("Analizar alertas", type="primary", use_container_width=True)
with col_btn2:
    pulsado_prm_rnm = st.button("PRM y RNM", use_container_width=True)
with col_btn3:
    pulsado_derivacion = st.button("Derivación (principales)", use_container_width=True)
with col_btn4:
    st.button("Limpiar", on_click=limpiar_todo, use_container_width=True)

if pulsado_analizar:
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
            st.session_state.df_alertas = pd.DataFrame(resultados)
            st.session_state.vista_activa = "alertas"
            st.session_state.alerta_derivacion_idx = None

if pulsado_prm_rnm:
    if asegurar_datos_analizados(texto_usuario):
        st.session_state.vista_activa = "prm_rnm"

if pulsado_derivacion:
    if asegurar_datos_analizados(texto_usuario):
        st.session_state.vista_activa = "derivacion"

df = st.session_state.df_alertas

if df is not None and not df.empty:
    if st.session_state.vista_activa == "prm_rnm":
        st.markdown("---")
        st.subheader("📋 PRM y RNM (orientación a partir de las alertas)")
        st.caption(
            "Clasificación orientativa en PRM y RNM basada únicamente en los datos extraídos de cada alerta; "
            "no sustituye la valoración clínica ni los datos de historia del paciente."
        )
        if st.button("⬅️ Volver a las alertas"):
            st.session_state.vista_activa = "alertas"
            st.rerun()

        filas_prm = []
        filas_rnm = []
        for idx_fila, fila in df.iterrows():
            categoria, detalle, accion = clasificar_prm_rnm(fila)
            item = {
                "idx": int(idx_fila),
                "categoria": categoria,
                "tipo": str(fila["Tipo de alerta"]),
                "farmacos": str(fila["Fármacos implicados"]),
                "motivo": str(fila["Motivo"]),
                "grado": str(fila["Grado"]),
                "detalle": detalle,
                "accion": accion,
            }
            if categoria.startswith("PRM"):
                filas_prm.append(item)
            else:
                filas_rnm.append(item)

        with st.expander(f"PRM — Problemas relacionados con medicamentos ({len(filas_prm)})", expanded=True):
            if filas_prm:
                for it in filas_prm:
                    c_tar, c_b = st.columns([5.2, 1.1])
                    with c_tar:
                        st.markdown(
                            f"""
                            <div class="tarjeta-prmrnm">
                                <div><strong>{html.escape(it["categoria"])}</strong> · <em>{html.escape(it["tipo"])} ({html.escape(it["grado"])})</em></div>
                                <div><strong>Fármacos / Motivo:</strong> {html.escape(it["farmacos"])} — {html.escape(it["motivo"])}</div>
                                <div><strong>Detalle:</strong> {html.escape(it["detalle"])}</div>
                                <div><small><strong>Revisión sugerida:</strong> {html.escape(it["accion"])}</small></div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                    with c_b:
                        if st.button(
                            "📄 Derivación médico",
                            key=f"btn_deriv_prm_{it['idx']}",
                            use_container_width=True,
                        ):
                            st.session_state.alerta_derivacion_idx = it["idx"]
            else:
                st.info("No se han clasificado alertas en PRM en esta tanda.")

        with st.expander(f"RNM — Resultados negativos asociados a la medicación ({len(filas_rnm)})", expanded=True):
            if filas_rnm:
                for it in filas_rnm:
                    c_tar, c_b = st.columns([5.2, 1.1])
                    with c_tar:
                        st.markdown(
                            f"""
                            <div class="tarjeta-prmrnm">
                                <div><strong>{html.escape(it["categoria"])}</strong> · <em>{html.escape(it["tipo"])} ({html.escape(it["grado"])})</em></div>
                                <div><strong>Fármacos / Motivo:</strong> {html.escape(it["farmacos"])} — {html.escape(it["motivo"])}</div>
                                <div><strong>Detalle:</strong> {html.escape(it["detalle"])}</div>
                                <div><small><strong>Revisión sugerida:</strong> {html.escape(it["accion"])}</small></div>
                            </div>
                            """,
                            unsafe_allow_html=True,
                        )
                    with c_b:
                        if st.button(
                            "📄 Derivación médico",
                            key=f"btn_deriv_rnm_{it['idx']}",
                            use_container_width=True,
                        ):
                            st.session_state.alerta_derivacion_idx = it["idx"]
            else:
                st.info("No se han clasificado alertas en RNM en esta tanda.")

        renderizar_panel_derivacion_activa(df)

    elif st.session_state.vista_activa == "derivacion":
        st.markdown("---")
        st.subheader("🚨 Principales para derivación (mucha importancia)")
        st.caption(
            "Solo alertas de máxima importancia con impacto clínico relevante o contraindicación registrada; "
            "el criterio clínico final corresponde al farmacéutico en la dispensación."
        )
        if st.button("⬅️ Volver a las alertas"):
            st.session_state.vista_activa = "alertas"
            st.rerun()

        principales = []
        for idx_fila, fila in df.iterrows():
            es_prioritaria, orientacion = es_de_mucha_importancia(fila)
            if es_prioritaria:
                principales.append(
                    {
                        "idx": int(idx_fila),
                        "tipo": str(fila["Tipo de alerta"]),
                        "farmacos": str(fila["Fármacos implicados"]),
                        "motivo": str(fila["Motivo"]),
                        "grado": str(fila["Grado"]),
                        "resumen": str(fila["Resumen del motivo"]),
                        "orientacion": orientacion,
                    }
                )

        if principales:
            for it in principales:
                c_tar, c_b = st.columns([5.2, 1.1])
                with c_tar:
                    st.markdown(
                        f"""
                        <div class="tarjeta-derivacion">
                            <div><strong>{html.escape(it["tipo"])}</strong> · <em>Grado: {html.escape(it["grado"])}</em></div>
                            <div><strong>Fármacos / Motivo:</strong> {html.escape(it["farmacos"])} — {html.escape(it["motivo"])}</div>
                            <div><strong>Resumen:</strong> {html.escape(it["resumen"])}</div>
                            <div><small>{html.escape(it["orientacion"])}</small></div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )
                with c_b:
                    if st.button(
                        "📄 Derivación médico",
                        key=f"btn_deriv_prio_{it['idx']}",
                        use_container_width=True,
                    ):
                        st.session_state.alerta_derivacion_idx = it["idx"]
        else:
            st.info("No hay alertas de máxima importancia para derivar en esta tanda.")

        renderizar_panel_derivacion_activa(df)

    else:
        total_imp = int((df["Grado"] == "Importante").sum())
        total_med = int((df["Grado"] == "Media").sum())
        total_sin = int((df["Grado"] == "Sin importancia").sum())

        st.success(f"Alertas generadas: **{len(df)}**")

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total alertas", len(df))
        m2.metric("Importante", total_imp)
        m3.metric("Media", total_med)
        m4.metric("Sin importancia", total_sin)

        st.selectbox(
            "Filtrar por grado:",
            ["Todas", "Importante", "Media", "Sin importancia"],
            key="filtro_grado",
        )

        df_filtrado = (
            df if st.session_state.filtro_grado == "Todas"
            else df[df["Grado"] == st.session_state.filtro_grado]
        )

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

        if df_filtrado.empty:
            st.info(f"No hay alertas con grado '{st.session_state.filtro_grado}' en esta tanda.")
        else:
            tipos_presentes = [t for t in ORDEN_TIPOS if (df_filtrado["Tipo de alerta"] == t).any()]
            otros_tipos = [t for t in df_filtrado["Tipo de alerta"].unique() if t not in ORDEN_TIPOS]

            for tipo_grupo in tipos_presentes + otros_tipos:
                sub_df = df_filtrado[df_filtrado["Tipo de alerta"] == tipo_grupo]
                total_grupo = int(sub_df["Nº alertas"].sum())
                titulo_exp = f"{tipo_grupo} ({total_grupo})"
                with st.expander(titulo_exp, expanded=True):
                    renderizar_grupo_con_botones(sub_df, clave_contexto=tipo_grupo)

        renderizar_panel_derivacion_activa(df)

        csv_data = df.to_csv(index=False, sep=";").encode("utf-8-sig")
        st.download_button(
            label="📥 Descargar tabla en CSV",
            data=csv_data,
            file_name="alertas_nodofarma.csv",
            mime="text/csv",
        )
