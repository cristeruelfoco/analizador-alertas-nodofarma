import html
import json
import re
from datetime import datetime
from pathlib import Path
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Analizador de Alertas NODOFARMA",
    page_icon="💊",
    layout="wide",
)

CLAVE_FARMACIAS_DEFECTO = "COFTE2026"
ADMIN_USUARIO_DEFECTO = "CRISTINA"
RUTA_TANDAS = Path(__file__).resolve().parent / "tandas_guardadas.json"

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
    "PRUEBA": "FARMACIA DE PRUEBA",
}

PRINCIPIOS_CONOCIDOS = {
    "eliquis": "apixabán",
    "apixaban": "apixabán",
    "celecoxib": "celecoxib",
    "xarelto": "rivaroxabán",
    "pradaxa": "dabigatrán",
    "sintrom": "acenocumarol",
    "aldocumar": "warfarina",
    "valsartan": "valsartán",
    "hidroclorotiazida": "hidroclorotiazida",
    "somazina": "citicolina",
    "citicolina": "citicolina",
    "metamizol": "metamizol",
    "alendronico": "ácido alendrónico",
    "furosemida": "furosemida",
    "bisoprolol": "bisoprolol",
    "nitrofix": "nitroglicerina",
    "alipza": "pitavastatina",
    "trajenta": "linagliptina",
    "citalopram": "citalopram",
    "alopurinol": "alopurinol",
    "acfol": "ácido fólico",
}


def leer_secreto(clave: str, defecto: str = "") -> str:
    try:
        secrets_obj = getattr(st, "secrets", None)
        if secrets_obj is not None and clave in secrets_obj:
            val = secrets_obj[clave]
            if val is not None and str(val).strip():
                return str(val).strip()
    except Exception:
        pass
    return defecto


def obtener_clave_farmacias() -> str:
    return leer_secreto("CLAVE_FARMACIAS", CLAVE_FARMACIAS_DEFECTO)


def obtener_clave_admin() -> str:
    for k in ("ADMIN_PASSWORD", "ADMIN_CLAVE", "APP_PASSWORD"):
        val = leer_secreto(k, "")
        if val:
            return val
    return obtener_clave_farmacias()


def cargar_tandas_disco() -> list[dict]:
    try:
        if not RUTA_TANDAS.exists():
            return []
        raw = json.loads(RUTA_TANDAS.read_text(encoding="utf-8"))
        if not isinstance(raw, list):
            return []
        tandas_ok = []
        for idx, item in enumerate(raw):
            if not isinstance(item, dict):
                continue
            registros = item.get("registros", [])
            if not isinstance(registros, list):
                registros = []
            df_t = pd.DataFrame(registros).reset_index(drop=True)
            tandas_ok.append(
                {
                    "id": str(item.get("id") or f"tanda_{idx}"),
                    "propietario": str(item.get("propietario") or ""),
                    "nombre_propietario": str(item.get("nombre_propietario") or item.get("propietario") or "Usuario"),
                    "nombre": str(item.get("nombre") or ""),
                    "fecha_hora": str(item.get("fecha_hora") or ""),
                    "df": df_t,
                }
            )
        return tandas_ok
    except Exception:
        return []


def guardar_tandas_disco(lista_tandas: list[dict]):
    try:
        serializable = []
        for t in lista_tandas:
            df_t = t.get("df")
            registros = df_t.to_dict(orient="records") if isinstance(df_t, pd.DataFrame) else []
            serializable.append(
                {
                    "id": t.get("id", ""),
                    "propietario": t.get("propietario", ""),
                    "nombre_propietario": t.get("nombre_propietario", ""),
                    "nombre": t.get("nombre", ""),
                    "fecha_hora": t.get("fecha_hora", ""),
                    "registros": registros,
                }
            )
        RUTA_TANDAS.write_text(json.dumps(serializable, ensure_ascii=False, indent=2), encoding="utf-8")
    except Exception:
        pass


def autenticar(usuario_entrada: str, clave_entrada: str) -> dict | None:
    u = (usuario_entrada or "").strip()
    p = (clave_entrada or "").strip()
    if not u or not p:
        return None

    admin_user = leer_secreto("ADMIN_USUARIO", ADMIN_USUARIO_DEFECTO)
    if admin_user and u.upper() == admin_user.upper():
        if p == obtener_clave_admin():
            return {
                "username": admin_user.upper(),
                "nombre": leer_secreto("ADMIN_NOMBRE", "Administración"),
                "rol": "admin",
            }
        return None

    u_norm = u.upper() if u.upper() == "PRUEBA" else u
    if u_norm in FARMACIAS_44001_44107:
        if p == obtener_clave_farmacias():
            return {
                "username": u_norm,
                "nombre": f"{u_norm} · {FARMACIAS_44001_44107[u_norm]}",
                "rol": "usuario",
            }
        return None

    return None


def exigir_login():
    if "sesion" not in st.session_state or not isinstance(st.session_state.sesion, dict):
        st.session_state.sesion = None

    if st.session_state.sesion is None:
        st.title("💊 Analizador de Alertas NODOFARMA")
        st.subheader("Iniciar sesión")
        with st.form("form_login", clear_on_submit=False):
            u_inp = st.text_input("Usuario")
            p_inp = st.text_input("Contraseña", type="password")
            enviar = st.form_submit_button("Entrar")
        if enviar:
            datos_sesion = autenticar(u_inp, p_inp)
            if datos_sesion:
                st.session_state.sesion = datos_sesion
                st.rerun()
            else:
                st.error("Usuario o contraseña incorrectos.")
        st.stop()


exigir_login()

sesion = st.session_state.sesion
es_admin = sesion.get("rol") == "admin"

if "df_alertas" not in st.session_state:
    st.session_state.df_alertas = None
if "tandas" not in st.session_state or not isinstance(st.session_state.tandas, list):
    st.session_state.tandas = cargar_tandas_disco()
if "tanda_activa" not in st.session_state:
    st.session_state.tanda_activa = None
if "vista" not in st.session_state:
    st.session_state.vista = "alertas"
if "filtro_grado" not in st.session_state:
    st.session_state.filtro_grado = "Todas"
if "texto_raw" not in st.session_state:
    st.session_state.texto_raw = ""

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
        .fila-leve {
            background-color: #EBF5FB;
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


def sin_tildes(texto: str) -> str:
    return (
        str(texto or "")
        .lower()
        .replace("á", "a")
        .replace("é", "e")
        .replace("í", "i")
        .replace("ó", "o")
        .replace("ú", "u")
        .replace("ü", "u")
    )


def limpiar_ruido(texto: str) -> str:
    limpio = re.sub(r"Crear\s+incidencia", " ", str(texto or ""), flags=re.IGNORECASE)
    limpio = re.sub(r"Alerta\s+Revisada", " ", limpio, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", limpio).strip()


def normalizar_tipo(tipo_raw: str) -> str:
    t = str(tipo_raw or "").upper().strip()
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
    return t.capitalize()


def extraer_bloques(texto_completo: str) -> list:
    texto = str(texto_completo or "").replace("\r\n", "\n").replace("\r", "\n").strip()
    coincidencias = list(PATRON_INICIO_ALERTA.finditer(texto))
    if not coincidencias:
        return []
    bloques = []
    for i, match in enumerate(coincidencias):
        inicio = match.start(1)
        fin = coincidencias[i + 1].start() if i + 1 < len(coincidencias) else len(texto)
        bloques.append((normalizar_tipo(match.group(1)), texto[inicio:fin].strip()))
    return bloques


def separar_elementos_pegados(cadena_encabezado: str) -> list:
    marcada = PATRON_CORTE_FORMA.sub(r"\1|||", cadena_encabezado)
    marcada = re.sub(
        r"(\d+\s*(?:mg|g|mcg|ml|ui|%))\s*(?=[A-ZÁÉÍÓÚÑ]{4,})",
        r"\1|||",
        marcada,
        flags=re.IGNORECASE,
    )
    elementos = []
    for parte in marcada.split("|||"):
        limpia = limpiar_ruido(parte).strip(" -•\t\n")
        if limpia:
            elementos.append(limpia)
    if len(elementos) == 1:
        m_cond = re.search(
            r"^(.*?(?:\b\d+\s*(?:mg|g|mcg|ml|ui|%)\b|"
            r"\b(?:COMPRIMIDOS(?:\s+RECUBIERTOS(?:\s+CON\s+PELICULA)?)?|CAPSULAS|SOBRES|"
            r"SOLUCION\s+ORAL|SUSPENSION\s+ORAL|JARABE|GOTAS\s+ORALES|INHALADOR|COLIRIO|POMADA|CREMA|GEL)\b))\s*"
            r"([A-ZÁÉÍÓÚÑ][A-ZÁÉÍÓÚÑa-záéíóúñ\s]{2,})$",
            elementos[0],
        )
        if m_cond:
            f_part = m_cond.group(1).strip()
            m_part = m_cond.group(2).strip()
            if f_part and m_part:
                return [f_part, m_part]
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
    if len(texto_util) > 170:
        texto_util = re.split(r",\s*tales\s+como\b", texto_util, maxsplit=1, flags=re.IGNORECASE)[0].strip(" .")
    if not texto_util:
        return f"Precaución relacionada con {motivo.lower()}."
    return texto_util[0].upper() + texto_util[1:] + "."


def detectar_etiqueta_farmaco(farmacos: str, cuerpo_norm: str) -> str:
    f_norm = sin_tildes(farmacos or "")
    for clave, desc in PRINCIPIOS_CONOCIDOS.items():
        if clave in f_norm or clave in cuerpo_norm:
            return desc
    nombre_corto = (farmacos.split(" + ")[0].strip() if farmacos else "").strip()
    return nombre_corto if nombre_corto else "este medicamento"


def extraer_dato_cuerpo_relevante(cuerpo_sin_corchetes: str, motivo: str) -> str:
    texto = re.sub(r"\b(?:IMPORTANCIA|MECANISMO|EVIDENCIAS|REFERENCIAS)\b\s*:?", " ", cuerpo_sin_corchetes, flags=re.IGNORECASE)
    texto = re.sub(r"\s+", " ", texto).strip(" .:-")
    if not texto or len(texto) < 12:
        return ""
    m_low = sin_tildes(motivo or "")
    t_low = sin_tildes(texto)
    if "angina" in m_low and any(k in t_low for k in ["suicid", "autolesi"]):
        return ""
    if "dislipem" in m_low and "insuficiencia renal" in t_low and len(t_low) < 25:
        return ""
    palabras_m = [
        re.sub(r"[^a-z]", "", sin_tildes(p))
        for p in (motivo or "").split()
        if len(re.sub(r"[^a-z]", "", sin_tildes(p))) >= 4
    ]
    oraciones = [o.strip(" .:-") for o in re.split(r"(?<=[.!?])\s+", texto) if len(o.strip(" .:-")) > 10]
    for p in palabras_m:
        for o in oraciones:
            if p in sin_tildes(o):
                limpia = o if o.endswith(".") else o + "."
                return limpia if len(limpia) <= 220 else limpia[:217].rsplit(" ", 1)[0] + "..."
    primera = oraciones[0] if oraciones else texto
    limpia = primera if primera.endswith(".") else primera + "."
    return limpia if len(limpia) <= 220 else limpia[:217].rsplit(" ", 1)[0] + "..."


def frase_ram_directa(etiqueta_f: str, motivo_txt: str, m_low: str, f_low: str, c_low: str) -> str:
    es_diabetes = "diabet" in m_low
    es_dislipemia = "dislipem" in m_low
    es_hiperuricemia = "hiperuricem" in m_low
    es_depresion = "depres" in m_low
    es_hta = any(k in m_low for k in ["hipertension", "tension arterial", "presion arterial"])
    es_angina_o_ci = any(k in m_low for k in ["angina", "cardiopatia isquem", "isquem", "infarto", "miocardio"])
    es_dolor = "dolor" in m_low

    if "furosemida" in f_low:
        if es_diabetes:
            return f"Precaución en persona diabética al tomar {etiqueta_f} porque puede producir hiperglucemia o descompensación del azúcar."
        if es_dislipemia:
            return f"Precaución en dislipemia con {etiqueta_f} porque puede alterar lípidos (colesterol/triglicéridos) de forma dosis-dependiente."
        if es_hiperuricemia:
            return f"Precaución en hiperuricemia con {etiqueta_f} porque puede elevar el ácido úrico y precipitar gota."

    if "alopurinol" in f_low:
        if es_diabetes:
            return f"Precaución en diabetes con {etiqueta_f} si se describe alteración metabólica; vigilar control glucémico."
        if es_depresion:
            return f"Precaución en depresión con {etiqueta_f} porque se han descrito casos raros de estado de ánimo bajo o cambios neuropsiquiátricos."
        if es_dislipemia:
            return f"Precaución en dislipemia con {etiqueta_f} si se asocia a alteración metabólica o función renal/hepática."
        if es_hta:
            return f"Precaución en hipertensión con {etiqueta_f} si aparecen cambios tensionales o síntomas cardiovasculares."
        if es_angina_o_ci:
            return f"Precaución en cardiopatía isquémica o angina con {etiqueta_f} ante posibles molestias torácicas o cambios cardíacos."
        if es_dolor:
            return f"Precaución si aparece dolor con {etiqueta_f}; valorar molestias digestivas (dolor abdominal, náuseas) o síntomas nuevos."

    if "bisoprolol" in f_low:
        if es_depresion:
            return f"Precaución en depresión con {etiqueta_f} porque puede favorecer decaimiento o trastornos del sueño."
        if es_dislipemia:
            return f"Precaución en dislipemia con {etiqueta_f} por posibles cambios en el perfil lipídico propios de betabloqueantes."
        if es_dolor:
            return f"Precaución si hay dolor con {etiqueta_f}; revisar si es molestia gastrointestinal (dolor abdominal, estreñimiento o diarrea)."

    if "alendronico" in f_low and es_dolor:
        return f"Precaución con {etiqueta_f} si hay dolor abdominal o retroesternal/esofágico; comprobar toma correcta para evitar irritación o úlcera esofágica."

    if "nitrofix" in f_low and es_dolor:
        return f"Precaución con {etiqueta_f} si aparece dolor abdominal, cefalea o malestar al usar el parche."

    if "acfol" in f_low and es_depresion:
        return f"Precaución en depresión con {etiqueta_f} porque se han notificado cambios anímicos o neuropsiquiátricos raros."

    if "citalopram" in f_low and es_dolor:
        return f"Precaución con {etiqueta_f} si aparece dolor osteomuscular o mialgia."

    if "alipza" in f_low and es_dolor:
        return f"Precaución con {etiqueta_f} si hay dolor abdominal o muscular; vigilar si se acompaña de malestar o síntomas de alarma."

    if "trajenta" in f_low:
        if es_hiperuricemia:
            return f"Precaución en hiperuricemia con {etiqueta_f} porque figura entre las reacciones metabólicas descritas."
        if es_dolor:
            return f"Precaución con {etiqueta_f} ante dolor osteomuscular o abdominal persistente."

    if "hiperglucemia" in c_low and es_diabetes:
        return f"Precaución en persona diabética con {etiqueta_f} porque una reacción adversa descrita es la hiperglucemia."
    if "hiperuricemia" in c_low and es_hiperuricemia:
        return f"Precaución en hiperuricemia con {etiqueta_f} porque puede aumentar el ácido úrico."

    return f"Precaución en {motivo_txt} con {etiqueta_f} porque {motivo_txt} figura como reacción adversa descrita; revisar si hay síntomas."


def extraer_resumen(tipo: str, motivo: str, cuerpo: str, farmacos: str = "") -> str:
    cuerpo_limpio = limpiar_ruido(cuerpo)
    cuerpo_sin_corchetes = re.sub(r"\[([^\]]+)\]", r"\1", cuerpo_limpio).strip()
    c_low = sin_tildes(cuerpo_sin_corchetes)
    m_low = sin_tildes(motivo or "")
    f_low = sin_tildes(farmacos or "")
    etiqueta_f = detectar_etiqueta_farmaco(farmacos, c_low)
    motivo_limpio = (motivo or "").strip()
    tiene_motivo = bool(motivo_limpio and m_low not in {"no especificado", "revisar detalle de la alerta"})
    motivo_txt = motivo_limpio.lower() if tiene_motivo else "la condición clínica indicada"
    dato_cuerpo = extraer_dato_cuerpo_relevante(cuerpo_sin_corchetes, motivo_limpio)
    nota = f" Detalle de la alerta: {dato_cuerpo}" if dato_cuerpo else ""

    if tipo == "Contraindicación":
        claves_adv = []
        if any(k in c_low for k in ["hipersensib", "alerg"]):
            claves_adv.append("alergia o hipersensibilidad al principio activo o a sus componentes")
        if any(k in c_low for k in ["hemorragia activa", "sangrado activo", "hemorragia clinicamente"]):
            claves_adv.append("sangrado activo clínicamente relevante")
        if any(k in c_low for k in ["lesion", "condicion", "riesgo de hemorragia grave", "riesgo de sangrado"]):
            claves_adv.append("lesiones o condiciones con alto riesgo de hemorragia grave")
        if any(k in c_low for k in ["anticoagulante", "antiagregante", "fibrinolit", "aine"]):
            claves_adv.append("uso concomitante con otros anticoagulantes o fármacos que aumenten el sangrado")
        if any(k in c_low for k in ["hepatica", "higado", "coagulopatia", "cirrosis"]):
            claves_adv.append("enfermedad hepática asociada a coagulopatía o riesgo relevante de sangrado")
        if any(k in c_low for k in ["renal", "aclaramiento", "creatinina", "dialisis"]):
            claves_adv.append("limitación o contraindicación por función renal")
        if any(k in c_low for k in ["embarazo", "gestacion", "teratogen"]):
            claves_adv.append("embarazo")
        if "lactancia" in c_low:
            claves_adv.append("lactancia")
        if any(k in c_low for k in ["trombo", "isquem", "infarto", "miocardio", "ictus", "cerebrovascular"]):
            claves_adv.append("antecedentes o riesgo trombótico/isquémico")

        if not claves_adv and tiene_motivo:
            claves_adv.append(motivo_txt)

        if claves_adv:
            if len(claves_adv) == 1:
                enum_txt = claves_adv[0]
            else:
                enum_txt = ", ".join(claves_adv[:-1]) + " o " + claves_adv[-1]

            contexto_motivo = f" ante el motivo registrado ({motivo_limpio})" if tiene_motivo else ""
            return (
                f"Esta alerta corresponde a las contraindicaciones asociadas a {etiqueta_f}{contexto_motivo}. "
                f"En resumen, el texto advierte de que no debe administrarse si el paciente presenta {enum_txt}, "
                f"por lo que conviene revisar el contexto clínico del paciente antes de dispensar."
            )

    if tipo == "Precaución":
        es_hta = any(k in m_low for k in ["hipertension", "tension arterial", "presion arterial"])
        es_angina_o_ci = any(k in m_low for k in ["angina", "cardiopatia isquem", "isquem", "infarto", "miocardio"])
        es_diabetes = "diabet" in m_low
        es_dolor = "dolor" in m_low
        es_cirugia = "cirug" in m_low
        es_depresion = "depres" in m_low
        es_dislipemia = "dislipem" in m
