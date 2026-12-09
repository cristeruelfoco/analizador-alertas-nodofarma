import html
import re
from datetime import datetime
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Analizador de Alertas NODOFARMA",
    page_icon="💊",
    layout="wide",
)

CLAVE_FARMACIAS_DEFECTO = "COFTE2026"
ADMIN_USUARIO_DEFECTO = "ADMIN"

FARMACIAS_44001_44107 = {
    "44001": "ISABEL SAN BENITO MIR",
    "44002": "IGNACIO RIVAS ESTABEN",
    "44003": "DAVID GRANERO GARCÍA",
    "44004": "ANDREA REPOLLES PIAZUELO",
    "44005": "FCIA. CARELA QUILEZ C.B.",
    "44006": "CARLOS ESTEVAN MARTINEZ",
    "44007": "Fcia C.B. ESPALLARGAS-MUÑOZ",
    "44008": "FCIA. ABRIL C.B.",
    "44009": "ROSA Mª VICENT JUAN",
    "44010": "CRISTINA REIG PALMÍ",
    "44011": "RAQUEL DOMINGUEZ NAVARRO",
    "44012": "RAQUEL MARCO ALMAZAN",
    "44013": "MARTA LÁZARO NAVARRO",
    "44014": "ANGEL RESA VICENTE",
    "44015": "Mª CARMEN VALERO ARENÓS",
    "44016": "MARTA GISBERT GARZARAN",
    "44017": "SILVIA GARCIA LUENGO",
    "44018": "NAHUM CALACEIT PASTOR",
    "44019": "Mª PILAR NAVARRO RUBIO",
    "44020": "CARMEN HERNAIZ LORCA",
    "44021": "OLGA BERNAL TORRES",
    "44022": "JOSE FCO. SEGARRA BOIX",
    "44023": "RAFAEL MOLINOS SANCHO",
    "44024": "CARMEN MARÍA PÉREZ CORES",
    "44025": "IGNACIO GALLEGO FUENTES",
    "44026": "TOMAS TENA MALLEN",
    "44027": "ELENA VOICU ANDREI",
    "44028": "CRISTINA GARZARAN RUEDA",
    "44029": "FCIA. GINER C.B.",
    "44030": "NIEVES GIL COLLADO",
    "44031": "Mª ASUNCION DOSSET RODRIGUEZ",
    "44032": "Sin asignar (32)",
    "44033": "Sin asignar (33)",
    "44034": "ENCARNACIÓN CARDO PRATS",
    "44035": "ROSA Mª SORIANO MILIAN",
    "44036": "JOSÉ LUIS MONTESINOS GUZMAN",
    "44037": "Mª PILAR ALCALA HERNANDEZ",
    "44038": "Sin asignar (38)",
    "44039": "SANTIAGO BORRÁS TORTAJADA",
    "44040": "LUCÍA FUENTES BELTRÁN",
    "44041": "ERIKA ROJANO PEGUERO",
    "44042": "ELENA DOMÍNGUEZ CARDONA",
    "44043": "RAQUEL GINER SANCHO",
    "44044": "Sin asignar (44)",
    "44045": "AMPARO BARBERA SOLDADO",
    "44046": "MARIA TENA LEDESMA",
    "44047": "Mª LUISA GARCIA CALVO",
    "44048": "IGNACIO GARGALLO PASCUAL",
    "44049": "MARTA DOSSET CLAVERÍA",
    "44050": "JUDITH ONTOJA RODRIGUEZ",
    "44051": "EVA MARIA CALATAYUD GOMEZ",
    "44052": "INMACULADA ALEPUZ TUDELA",
    "44053": "MARÍA GUILLÉN ALVIRA",
    "44054": "MARIANO ANTº GIMENEZ ZURIAGA",
    "44055": "FARMACIA TORICO 13 C.B.",
    "44056": "ANA LAFUENTE MUÑOZ",
    "44057": "CARMEN MATEO BONO",
    "44058": "BEATRIZ TELLO ROCA",
    "44059": "DANIEL MARCO MARTIN",
    "44060": "Mª TERESA TORTAJADA MARTINEZ",
    "44061": "Mª LUISA SANCHIS GASCO",
    "44062": "ESTHER ESCORIHUELA GALINDO",
    "44063": "FARMACIA OPTICA VALDERROBRES C.B.",
    "44064": "ANA IULIANA AMBRUS",
    "44065": "BELEN GALVE MARTIN",
    "44066": "ROSA DEL CARMEN SORLI RODA",
    "44067": "ELISA DOBÓN PÉREZ",
    "44068": "CAYETANO GIL HERNANDEZ",
    "44069": "ANA ISABEL ROMERO PEREZ",
    "44070": "FCIA. BEATRIZ PEREZ-ELENA PEREZ, S.C.",
    "44071": "ANA ISABEL ANTON GILABERT",
    "44072": "SILVIA GOMEZ CATALAN",
    "44073": "CANDELA MARTÍNEZ AUCEJO",
    "44074": "Mª ELENA BEL ROÉ",
    "44075": "Mª JOSE VILLAFRANCA DOIZ",
    "44076": "MANUELA VICENTE JUDEZ",
    "44077": "CARMEN BERNUZ MARTÍNEZ",
    "44078": "MARÍA CLAVERA TARRAGÓ",
    "44079": "NURIA COLOMER GARCIA",
    "44080": "ANA VERDECHO SANCHO",
    "44081": "ANGELA FUENTES GUADALAJARA",
    "44082": "Sin asignar (82)",
    "44083": "JUAN SANCHEZ RECUENCO",
    "44084": "PABLO RUBIO ALIAGA",
    "44085": "Mª TERESA GARCÍA CUBEDO",
    "44086": "ENCARNACION CASES CULLA",
    "44087": "CRISTINA FERNÁNDEZ FDEZ. DE LARREA",
    "44088": "DESAMPARADOS ESTELLES MONTESINOS",
    "44089": "MARTA ITUERO GARCÍA",
    "44090": "JUAN PEDRO DEL ÁGUILA MARTÍN",
    "44091": "JUAN VICTORIA BOSCA",
    "44092": "JOSE ANGEL EJARQUE VILLORO",
    "44093": "Mª ISABEL BERTOMEU BARRERES",
    "44094": "Mª PAZ PIQUER MELENDEZ",
    "44095": "VICENTA VILA ALEIXANDRE",
    "44096": "PABLO PEIRO LLORET",
    "44097": "MONTSERRAT ALLOZA FERRER",
    "44098": "Mª REYES MONSONIS PEIRATS",
    "44099": "ENCARNACION YUSTE PLUMED",
    "44100": "FRANCISCO ANTº. CASAMAYOR SEBASTIA",
    "44101": "MARTA ABAD HOGELAND",
    "44102": "Sin asignar (102)",
    "44103": "Sin asignar (103)",
    "44104": "Mª CARMEN ROZALEN ESCRICHE",
    "44105": "ANTONIO HERNANDEZ TORRES",
    "44106": "NOELI MUÑOZ GIMENEZ",
    "44107": "Mª FRANCISCA MUÑOZ ESPILEZ",
}


def obtener_clave_farmacias() -> str:
    return str(st.secrets.get("CLAVE_FARMACIAS", CLAVE_FARMACIAS_DEFECTO))


def obtener_clave_admin() -> str:
    if "ADMIN_PASSWORD" in st.secrets and str(st.secrets["ADMIN_PASSWORD"]).strip():
        return str(st.secrets["ADMIN_PASSWORD"]).strip()
    if "usuarios" in st.secrets:
        for _, datos in st.secrets["usuarios"].items():
            if str(datos.get("rol", "")).strip().lower() == "admin" and datos.get("password"):
                return str(datos["password"])
    if "APP_PASSWORD" in st.secrets and str(st.secrets["APP_PASSWORD"]).strip():
        return str(st.secrets["APP_PASSWORD"]).strip()
    return CLAVE_FARMACIAS_DEFECTO


def validar_credenciales(usuario_raw: str, password_ingresada: str) -> dict | None:
    usuario_limpio = usuario_raw.strip()
    if not usuario_limpio or not password_ingresada:
        return None

    admin_user = str(st.secrets.get("ADMIN_USUARIO", ADMIN_USUARIO_DEFECTO)).strip()
    if admin_user and usuario_limpio.upper() == admin_user.upper():
        if password_ingresada == obtener_clave_admin():
            return {
                "username": usuario_limpio.upper(),
                "nombre": str(st.secrets.get("ADMIN_NOMBRE", "Administración")).strip(),
                "rol": "admin",
            }
        return None

    if "usuarios" in st.secrets:
        cfg = st.secrets["usuarios"].get(usuario_limpio) or st.secrets["usuarios"].get(usuario_limpio.lower())
        if cfg:
            rol_cfg = str(cfg.get("rol", "usuario")).strip().lower()
            clave_cfg = str(cfg.get("password", "")).strip()
            if rol_cfg == "admin":
                clave_valida = clave_cfg or obtener_clave_admin()
            else:
                clave_valida = clave_cfg or obtener_clave_farmacias()
            if clave_valida and password_ingresada == clave_valida:
                return {
                    "username": usuario_limpio,
                    "nombre": str(cfg.get("nombre", usuario_limpio)).strip(),
                    "rol": rol_cfg,
                }
            return None

    if usuario_limpio in FARMACIAS_44001_44107:
        if password_ingresada == obtener_clave_farmacias():
            nombre_fcia = FARMACIAS_44001_44107[usuario_limpio]
            return {
                "username": usuario_limpio,
                "nombre": f"{usuario_limpio} · {nombre_fcia}",
                "rol": "usuario",
            }
        return None

    return None


def verificar_acceso():
    if "usuario_actual" not in st.session_state:
        st.session_state.usuario_actual = None

    if st.session_state.usuario_actual is None:
        st.title("Acceso restringido - Analizador NODOFARMA")
        st.caption("Introduce tu usuario y contraseña.")

        usuario_ingresado = st.text_input("Usuario:")
        password_ingresada = st.text_input("Contraseña:", type="password")

        if st.button("Entrar"):
            sesion = validar_credenciales(usuario_ingresado, password_ingresada)
            if sesion is not None:
                st.session_state.usuario_actual = sesion
                st.rerun()
            else:
                st.error("Usuario o contraseña incorrectos.")
        st.stop()


verificar_acceso()

usuario_info = st.session_state.usuario_actual
es_admin = usuario_info["rol"] == "admin"

if "df_alertas" not in st.session_state:
    st.session_state.df_alertas = None
if "tandas_guardadas" not in st.session_state:
    st.session_state.tandas_guardadas = []
if "tanda_activa_id" not in st.session_state:
    st.session_state.tanda_activa_id = None
if "vista_activa" not in st.session_state:
    st.session_state.vista_activa = "alertas"
if "filtro_grado" not in st.session_state:
    st.session_state.filtro_grado = "Todas"
if "texto_alerta_input" not in st.session_state:
    st.session_state.texto_alerta_input = ""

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
        .derivacion-pequena {
            font-size: 12px;
            line-height: 1.35;
            color: #374151;
            display: block;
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


def texto_derivacion_fila(tipo: str, grado: str, motivo: str, resumen: str) -> str:
    es_prio, _ = es_de_mucha_importancia(
        pd.Series(
            {
                "Tipo de alerta": tipo,
                "Grado": grado,
                "Motivo": motivo,
                "Resumen del motivo": resumen,
            }
        )
    )
    if es_prio:
        return "Sí — Valorar derivación médica"
    if str(grado) == "Importante":
        return "Valorar consulta médica"
    return "No prioritaria"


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
    derivacion = texto_derivacion_fila(tipo, grado, motivo_formateado, resumen)

    return {
        "Tipo de alerta": tipo,
        "Fármacos implicados": limpiar_ruido_interfaz(farmacos),
        "Motivo": motivo_formateado,
        "Grado": grado,
        "Resumen del motivo": resumen,
        "Derivación al médico": derivacion,
    }


def formatear_etiqueta_tanda(tanda: dict) -> str:
    fecha_reg = tanda.get("fecha_hora", "")
    detalle = f"{tanda['nombre']} · {fecha_reg} · {len(tanda['df'])} alertas" if tanda["nombre"] else f"{fecha_reg} · {len(tanda['df'])} alertas"
    if es_admin:
        return f"[{tanda['nombre_propietario']}] {detalle}"
    return detalle


def tandas_visibles_para_usuario() -> list[dict]:
    if es_admin:
        return st.session_state.tandas_guardadas
    return [t for t in st.session_state.tandas_guardadas if t["propietario"] == usuario_info["username"]]


def guardar_tanda_actual(df_actual: pd.DataFrame, identificativo: str = ""):
    ahora = datetime.now()
    fecha_hora = ahora.strftime("%Y-%m-%d %H:%M:%S")
    nombre_limpio = identificativo.strip()
    df_copia = df_actual.copy().reset_index(drop=True)
    tanda_id = f"{usuario_info['username']}_{ahora.strftime('%Y%m%d%H%M%S%f')}"
    nueva_tanda = {
        "id": tanda_id,
        "propietario": usuario_info["username"],
        "nombre_propietario": usuario_info["nombre"],
        "nombre": nombre_limpio,
        "fecha_hora": fecha_hora,
        "df": df_copia,
    }
    st.session_state.tandas_guardadas.insert(0, nueva_tanda)
    st.session_state.tandas_guardadas = st.session_state.tandas_guardadas[:300]
    st.session_state.tanda_activa_id = tanda_id


def eliminar_alertas_de_tanda(tanda_id: str, indices_a_borrar: list[int]):
    for tanda in st.session_state.tandas_guardadas:
        if tanda["id"] == tanda_id:
            df_tanda = tanda["df"].reset_index(drop=True)
            df_restante = df_tanda.drop(index=indices_a_borrar).reset_index(drop=True)
            tanda["df"] = df_restante
            if st.session_state.tanda_activa_id == tanda_id:
                st.session_state.df_alertas = df_rest
