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
                st.session_state.df_alertas = df_restante.copy()
            break


def eliminar_alertas_activas(indices_a_borrar: list[int]):
    if st.session_state.df_alertas is None or st.session_state.df_alertas.empty:
        return
    df_actual = st.session_state.df_alertas.reset_index(drop=True)
    df_restante = df_actual.drop(index=indices_a_borrar).reset_index(drop=True)
    st.session_state.df_alertas = df_restante
    if st.session_state.tanda_activa_id:
        for tanda in st.session_state.tandas_guardadas:
            if tanda["id"] == st.session_state.tanda_activa_id:
                tanda["df"] = df_restante.copy()
                break


def construir_resumen_farmacias() -> pd.DataFrame:
    tandas = st.session_state.tandas_guardadas
    filas = []
    for cod, nombre_fcia in FARMACIAS_44001_44107.items():
        tandas_fcia = [t for t in tandas if t["propietario"] == cod]
        n_tandas = len(tandas_fcia)
        n_alertas = sum(len(t["df"]) for t in tandas_fcia)
        ultimo_reg = max((t.get("fecha_hora", "") for t in tandas_fcia), default="")
        filas.append(
            {
                "Código": cod,
                "Farmacia": nombre_fcia,
                "Tandas guardadas": n_tandas,
                "Alertas guardadas": n_alertas,
                "Último registro": ultimo_reg if ultimo_reg else "Sin registros",
            }
        )
    return pd.DataFrame(filas)


def renderizar_tabla_grupo(sub_df: pd.DataFrame) -> str:
    columnas_visibles = ["Fármacos implicados", "Motivo", "Grado", "Resumen del motivo", "Derivación al médico"]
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
            elif col == "Derivación al médico":
                celdas.append(f'<td><span class="derivacion-pequena">{html.escape(valor)}</span></td>')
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
        st.session_state.df_alertas = pd.DataFrame(resultados).reset_index(drop=True)
        st.session_state.tanda_activa_id = None
        return True

    if st.session_state.df_alertas is None or st.session_state.df_alertas.empty:
        st.warning("Primero pega y analiza alertas (o carga un CSV guardado) para poder usar esta vista.")
        return False

    return True


def limpiar_todo():
    st.session_state.texto_alerta_input = ""
    st.session_state.df_alertas = None
    st.session_state.tanda_activa_id = None
    st.session_state.vista_activa = "alertas"
    st.session_state.filtro_grado = "Todas"


col_t1, col_t2 = st.columns([4.2, 1.3])
with col_t1:
    st.title("💊 Analizador de Alertas NODOFARMA")
    rol_texto = "Administración (ve todas las tandas)" if es_admin else "Cuenta de farmacia"
    st.caption(f"Sesión iniciada como **{usuario_info['nombre']}** ({rol_texto}).")
with col_t2:
    if st.button("Cerrar sesión", use_container_width=True):
        st.session_state.usuario_actual = None
        st.session_state.df_alertas = None
        st.session_state.tanda_activa_id = None
        st.rerun()

if es_admin:
    with st.expander("📊 Resumen por farmacia (44001–44107) y fechas de registro", expanded=False):
        df_resumen_fcias = construir_resumen_farmacias()
        solo_con_tandas = st.checkbox("Mostrar solo farmacias con tandas guardadas", value=False, key="chk_solo_activas_admin")
        if solo_con_tandas:
            df_mostrar_fcias = df_resumen_fcias[df_resumen_fcias["Tandas guardadas"] > 0]
        else:
            df_mostrar_fcias = df_resumen_fcias
        st.dataframe(df_mostrar_fcias, use_container_width=True, hide_index=True)

with st.expander("💾 Tandas guardadas y cargar CSV", expanded=False):
    col_hist, col_up = st.columns([1.5, 1.3])
    with col_hist:
        visibles = tandas_visibles_para_usuario()
        if es_admin and visibles:
            usuarios_disponibles = ["Todos"] + sorted({t["nombre_propietario"] for t in visibles})
            filtro_user = st.selectbox("Filtrar por farmacia / usuario:", usuarios_disponibles, key="filtro_usuario_admin")
            if filtro_user != "Todos":
                visibles = [t for t in visibles if t["nombre_propietario"] == filtro_user]

        if visibles:
            mapa_tandas = {formatear_etiqueta_tanda(t): t for t in visibles}
            etiquetas = list(mapa_tandas.keys())
            idx_def = 0
            if st.session_state.tanda_activa_id:
                for idx_e, etq in enumerate(etiquetas):
                    if mapa_tandas[etq]["id"] == st.session_state.tanda_activa_id:
                        idx_def = idx_e
                        break

            elegida_hist = st.selectbox("Tandas guardadas:", etiquetas, index=idx_def, key="sel_guardada")
            tanda_sel = mapa_tandas[elegida_hist]

            c_rec, c_del = st.columns([1.2, 1.0])
            with c_rec:
                if st.button("Abrir tanda", key="btn_abrir_tanda"):
                    st.session_state.tanda_activa_id = tanda_sel["id"]
                    st.session_state.df_alertas = tanda_sel["df"].copy().reset_index(drop=True)
                    st.session_state.vista_activa = "alertas"
                    st.rerun()
            with c_del:
                if st.button("Borrar tanda", key="btn_borrar_tanda"):
                    st.session_state.tandas_guardadas = [
                        t for t in st.session_state.tandas_guardadas if t["id"] != tanda_sel["id"]
                    ]
                    if st.session_state.tanda_activa_id == tanda_sel["id"]:
                        st.session_state.tanda_activa_id = None
                    st.rerun()

            df_tanda_sel = tanda_sel["df"].reset_index(drop=True)
            st.markdown(
                f"**Registrada:** `{tanda_sel.get('fecha_hora', '')}` · **Borrar alertas de:** `{formatear_etiqueta_tanda(tanda_sel)}`"
            )
            if df_tanda_sel.empty:
                st.caption("Esta tanda ya no tiene alertas.")
            else:
                mapa_alertas_tanda = {
                    f"#{i + 1} · [{r['Tipo de alerta']}] {r['Fármacos implicados']} — {r['Motivo']} ({r['Grado']})": i
                    for i, r in df_tanda_sel.iterrows()
                }
                seleccion_borrar_tanda = st.multiselect(
                    "Selecciona alertas a borrar de esta tanda:",
                    list(mapa_alertas_tanda.keys()),
                    key=f"ms_borrar_tanda_{tanda_sel['id']}",
                )
                if st.button("🗑️ Borrar alertas seleccionadas de la tanda", key="btn_borrar_alertas_tanda"):
                    if seleccion_borrar_tanda:
                        ids_borrar = [mapa_alertas_tanda[etq] for etq in seleccion_borrar_tanda]
                        eliminar_alertas_de_tanda(tanda_sel["id"], ids_borrar)
                        st.toast("Alertas borradas de la tanda.")
                        st.rerun()
                    else:
                        st.warning("Selecciona al menos una alerta para borrar.")
        else:
            st.caption("No hay tandas guardadas para mostrar.")

    with col_up:
        archivo_csv = st.file_uploader("Cargar CSV guardado:", type=["csv"], key="subir_csv")
        if archivo_csv is not None:
            try:
                df_cargado = pd.read_csv(archivo_csv, sep=";")
                requeridas = {"Tipo de alerta", "Fármacos implicados", "Motivo", "Grado", "Resumen del motivo"}
                if requeridas.issubset(set(df_cargado.columns)):
                    if "Derivación al médico" not in df_cargado.columns:
                        df_cargado["Derivación al médico"] = df_cargado.apply(
                            lambda r: texto_derivacion_fila(
                                r["Tipo de alerta"], r["Grado"], r["Motivo"], r["Resumen del motivo"]
                            ),
                            axis=1,
                        )
                    st.session_state.df_alertas = df_cargado.reset_index(drop=True)
                    st.session_state.tanda_activa_id = None
                    st.session_state.vista_activa = "alertas"
                else:
                    st.error("El CSV no tiene las columnas esperadas del Analizador NODOFARMA.")
            except Exception as exc:
                st.error(f"No se pudo leer el CSV: {exc}")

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
            st.session_state.df_alertas = pd.DataFrame(resultados).reset_index(drop=True)
            st.session_state.tanda_activa_id = None
            st.session_state.vista_activa = "alertas"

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
        for _, fila in df.iterrows():
            categoria, detalle, accion = clasificar_prm_rnm(fila)
            item = {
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
            else:
                st.info("No se han clasificado alertas en PRM en esta tanda.")

        with st.expander(f"RNM — Resultados negativos asociados a la medicación ({len(filas_rnm)})", expanded=True):
            if filas_rnm:
                for it in filas_rnm:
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
            else:
                st.info("No se han clasificado alertas en RNM en esta tanda.")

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
        for _, fila in df.iterrows():
            es_prioritaria, orientacion = es_de_mucha_importancia(fila)
            if es_prioritaria:
                principales.append(
                    {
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
        else:
            st.info("No hay alertas de máxima importancia para derivar en esta tanda.")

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
                total_grupo = len(sub_df)
                titulo_exp = f"{tipo_grupo} ({total_grupo})"
                with st.expander(titulo_exp, expanded=True):
                    st.markdown(renderizar_tabla_grupo(sub_df), unsafe_allow_html=True)

        with st.expander("🗑️ Borrar alertas de la tanda actual", expanded=False):
            mapa_activas = {
                f"#{i + 1} · [{r['Tipo de alerta']}] {r['Fármacos implicados']} — {r['Motivo']} ({r['Grado']})": i
                for i, r in df.reset_index(drop=True).iterrows()
            }
            sel_borrar_activas = st.multiselect(
                "Selecciona las alertas que quieres eliminar de la tabla actual:",
                list(mapa_activas.keys()),
                key="ms_borrar_activas",
            )
            if st.button("🗑️ Eliminar seleccionadas", key="btn_eliminar_activas"):
                if sel_borrar_activas:
                    ids_borrar = [mapa_activas[etq] for etq in sel_borrar_activas]
                    eliminar_alertas_activas(ids_borrar)
                    st.toast("Alertas eliminadas.")
                    st.rerun()
                else:
                    st.warning("Selecciona al menos una alerta para eliminar.")

        col_g1, col_g2, col_g3, _ = st.columns([1.8, 1.2, 1.5, 1.5])
        with col_g1:
            nombre_tanda = st.text_input(
                "Nombre o identificativo de la tanda:",
                placeholder="Ej. Mostrador mañana, Paciente 1...",
                label_visibility="collapsed",
                key="nombre_tanda_input",
            )
        with col_g2:
            if st.button("💾 Guardar tanda", use_container_width=True):
                guardar_tanda_actual(df, nombre_tanda)
                st.toast("Tanda guardada en tu cuenta.")
        with col_g3:
            csv_data = df.to_csv(index=False, sep=";").encode("utf-8-sig")
            st.download_button(
                label="📥 Descargar CSV",
                data=csv_data,
                file_name="alertas_nodofarma.csv",
                mime="text/csv",
                use_container_width=True,
            )
