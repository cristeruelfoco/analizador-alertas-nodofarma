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

COMPLEMENTOS_COMUNES = [
    "Hipérico / Hierba de San Juan",
    "Ginkgo biloba",
    "Ajo",
    "Ginseng",
    "Omega-3 / Aceite de pescado",
    "Magnesio",
    "Cúrcuma / Curcumina",
    "Té verde",
    "Melatonina",
    "Valeriana",
    "Coenzima Q10",
]

REGLAS_COMPLEMENTOS = [
    {
        "claves_comp": ["hiperico", "hierba de san juan", "hypericum"],
        "claves_med": [
            "anticoag", "warfar", "acenocumarol", "apixaban", "rivaroxaban", "dabigatran",
            "antidepres", "sertral", "fluoxet", "paroxet", "escitalopram", "citalopram", "venlafax", "duloxet",
            "anticoncept", "etinilestradiol", "digoxin", "tacrolimus", "ciclospor", "simvastat", "atorvastat",
            "amlodip", "nifedip", "omeprazol", "clopidogrel",
        ],
        "nivel": "Cuidado alto",
        "resumen": "Posible inducción enzimática / serotonina: puede reducir eficacia de fármacos o favorecer síndrome serotoninérgico.",
        "accion": "Revisar con el médico o farmacéutico antes de mantener el complemento; vigilar respuesta clínica.",
    },
    {
        "claves_comp": ["ginkgo", "ajo", "omega-3", "omega 3", "aceite de pescado", "curcuma", "curcumina"],
        "claves_med": [
            "anticoag", "antiagreg", "warfar", "acenocumarol", "apixaban", "rivaroxaban", "dabigatran",
            "clopidogrel", "ticagrelor", "prasugrel", "aas", "acido acetilsalicilico", "aspirin", "aines",
            "ibuprof", "naprox", "diclofen",
        ],
        "nivel": "Cuidado alto",
        "resumen": "Posible suma de efecto antiagregante/anticoagulante y mayor riesgo de sangrado o hematomas.",
        "accion": "Observar signos de sangrado (encías, hematomas, melenas) y valorar ajuste o suspensión con el médico.",
    },
    {
        "claves_comp": ["magnesio", "calcio", "hierro", "zinc"],
        "claves_med": [
            "levotirox", "ciproflox", "levoflox", "moxiflox", "doxicicl", "tetracicl", "minocicl",
            "alendron", "risedron", "ibandron", "zoledron", "doluteg", "raltegrav", "eltrombopag",
        ],
        "nivel": "Precaución moderada",
        "resumen": "Los cationes polivalentes pueden formar quelatos y disminuir la absorción del medicamento si se toman juntos.",
        "accion": "Separar las tomas (habitualmente al menos 2–4 horas según el fármaco) y comprobar pauta.",
    },
    {
        "claves_comp": ["valeriana", "melatonina", "pasionaria", "lúpulo", "lupulo", "kava"],
        "claves_med": [
            "benzodiazep", "lorazepam", "diazep", "alprazol", "lormetazepam", "zolpid", "zopiclon",
            "opioid", "tramad", "codein", "morfina", "antihistamin", "sedant", "antidepres", "alcohol",
        ],
        "nivel": "Precaución moderada",
        "resumen": "Posible adición de sedación, somnolencia o depresión del sistema nervioso central.",
        "accion": "Vigilar somnolencia excesiva, mareo o precaución al conducir y valorar con el paciente.",
    },
    {
        "claves_comp": ["ginseng"],
        "claves_med": [
            "warfar", "acenocumarol", "anticoag", "insul", "metform", "antidiabet", "glimepir", "gliclaz",
            "antidepres", "imao",
        ],
        "nivel": "Precaución moderada",
        "resumen": "Posible variabilidad en glucemia, presión arterial o respuesta a anticoagulantes/antidepresivos.",
        "accion": "Controlar glucemia o signos clínicos y revisar tolerancia con el médico.",
    },
    {
        "claves_comp": ["te verde", "catequinas", "extracto de te verde"],
        "claves_med": [
            "nadolol", "atenol", "propranol", "anticoag", "warfar", "hierro", "hepatotox",
        ],
        "nivel": "Precaución moderada",
        "resumen": "Posible reducción de niveles de ciertos fármacos o precaución hepática/absorción según dosis y extracto.",
        "accion": "Revisar dosis diaria del extracto y consultar si aparece malestar o cambio en el control clínico.",
    },
    {
        "claves_comp": ["coenzima q10", "q10", "ubiquinol"],
        "claves_med": [
            "warfar", "acenocumarol", "anticoag", "antihipert", "enalapr", "ramipr", "losart", "amlodip",
        ],
        "nivel": "Precaución moderada",
        "resumen": "Posible efecto aditivo sobre la presión arterial o variación de respuesta a anticoagulantes cumarínicos.",
        "accion": "Controlar presión arterial o parámetros habituales y consultar si hay cambios.",
    },
]


def leer_secreto(clave: str, defecto: str = "") -> str:
    try:
        if clave in st.secrets:
            val = st.secrets[clave]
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
    if not RUTA_TANDAS.exists():
        return []
    try:
        raw = json.loads(RUTA_TANDAS.read_text(encoding="utf-8"))
        if not isinstance(raw, list):
            return []
        tandas_ok = []
        for item in raw:
            registros = item.get("registros", [])
            df_t = pd.DataFrame(registros).reset_index(drop=True)
            tandas_ok.append(
                {
                    "id": item.get("id", ""),
                    "propietario": item.get("propietario", ""),
                    "nombre_propietario": item.get("nombre_propietario", ""),
                    "nombre": item.get("nombre", ""),
                    "fecha_hora": item.get("fecha_hora", ""),
                    "df": df_t,
                }
            )
        return tandas_ok
    except Exception:
        return []


def guardar_tandas_disco(lista_tandas: list[dict]):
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
    if "sesion" not in st.session_state:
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
es_admin = sesion["rol"] == "admin"

if "df_alertas" not in st.session_state:
    st.session_state.df_alertas = None
if "tandas" not in st.session_state:
    st.session_state.tandas = cargar_tandas_disco()
if "tanda_activa" not in st.session_state:
    st.session_state.tanda_activa = None
if "vista" not in st.session_state:
    st.session_state.vista = "alertas"
if "filtro_grado" not in st.session_state:
    st.session_state.filtro_grado = "Todas"
if "texto_raw" not in st.session_state:
    st.session_state.texto_raw = ""
if "meds_paciente_texto" not in st.session_state:
    st.session_state.meds_paciente_texto = ""
if "comp_sel_lista" not in st.session_state:
    st.session_state.comp_sel_lista = []
if "comp_extra_texto" not in st.session_state:
    st.session_state.comp_extra_texto = ""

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
        .tarjeta-cuidado-alto {
            background-color: #FDEDEC;
            border-left: 5px solid #C0392B;
            padding: 12px 16px;
            border-radius: 6px;
            margin-bottom: 10px;
            color: #1f2937;
        }
        .tarjeta-cuidado-media {
            background-color: #FEF9E7;
            border-left: 5px solid #D4AC0D;
            padding: 12px 16px;
            border-radius: 6px;
            margin-bottom: 10px;
            color: #1f2937;
        }
        div[data-testid="stHorizontalBlock"] > div:nth-child(1) button {
            background-color: #C0392B !important;
            color: #FFFFFF !important;
            border: 1px solid #A93226 !important;
            font-weight: 600;
        }
        div[data-testid="stHorizontalBlock"] > div:nth-child(2) button {
            background-color: #1E8449 !important;
            color: #FFFFFF !important;
            border: 1px solid #196F3D !important;
            font-weight: 600;
        }
        div[data-testid="stHorizontalBlock"] > div:nth-child(3) button {
            background-color: #2471A3 !important;
            color: #FFFFFF !important;
            border: 1px solid #1F618D !important;
            font-weight: 600;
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
        texto.lower()
        .replace("á", "a")
        .replace("é", "e")
        .replace("í", "i")
        .replace("ó", "o")
        .replace("ú", "u")
        .replace("ü", "u")
    )


def limpiar_ruido(texto: str) -> str:
    limpio = re.sub(r"Crear\s+incidencia", " ", texto, flags=re.IGNORECASE)
    limpio = re.sub(r"Alerta\s+Revisada", " ", limpio, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", limpio).strip()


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
        bloques.append((normalizar_tipo(match.group(1)), texto[inicio:fin].strip()))
    return bloques


def separar_elementos_pegados(cadena_encabezado: str) -> list:
    marcada = PATRON_CORTE_FORMA.sub(r"\1|||", cadena_encabezado)
    elementos = []
    for parte in marcada.split("|||"):
        limpia = limpiar_ruido(parte).strip(" -•\t\n")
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
    if len(texto_util) > 170:
        texto_util = re.split(r",\s*tales\s+como\b", texto_util, maxsplit=1, flags=re.IGNORECASE)[0].strip(" .")
    if not texto_util:
        return f"Precaución relacionada con {motivo.lower()}."
    return texto_util[0].upper() + texto_util[1:] + "."


def extraer_resumen(tipo: str, motivo: str, cuerpo: str) -> str:
    cuerpo_limpio = limpiar_ruido(cuerpo)
    bloques_imp = re.findall(
        r"\bIMPORTANCIA\b\s*(.*?)(?=\s*\b(?:IMPORTANCIA|MECANISMO|EVIDENCIAS|REFERENCIAS)\b|$)",
        cuerpo_limpio,
        re.IGNORECASE,
    )
    if bloques_imp:
        elegido = bloques_imp[-1].strip(" .:-") if len(bloques_imp) > 1 else bloques_imp[0].strip(" .:-")
        if len(bloques_imp) == 1:
            elegido = re.split(r"(?<=[.!?])\s+", elegido)[0].strip(" .:-")
        if elegido:
            return elegido + ("." if not elegido.endswith(".") else "")
    secciones = [
        re.sub(r"\[([^\]]+)\]", r"\1", s.strip(" .:-"))
        for s in re.split(r"\s+-\s+", " " + cuerpo_limpio)
        if s.strip()
    ]
    if motivo and len(motivo) > 2:
        claves = [
            re.sub(r"[^a-z]", "", sin_tildes(p))
            for p in motivo.split()
            if len(re.sub(r"[^a-z]", "", sin_tildes(p))) >= 4
        ]
        for clave in claves:
            for sec in secciones:
                if clave and clave in sin_tildes(sec):
                    return sintetizar_con_motivo(sec, motivo)
    if secciones:
        return sintetizar_con_motivo(secciones[0], motivo)
    return f"Alerta de {tipo.lower()} por {motivo.lower()}."


def determinar_grado(tipo: str, motivo: str, cuerpo: str) -> str:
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


def es_mucha_importancia(row: pd.Series) -> tuple[bool, str]:
    tipo = str(row["Tipo de alerta"])
    grado = str(row["Grado"])
    texto_ref = sin_tildes(f"{row['Motivo']} {row['Resumen del motivo']}")
    impacto_alto = any(
        k in texto_ref
        for k in [
            "hemorrag", "anafilax", "rabdomiolisis", "agranulocitosis",
            "insuficiencia renal", "insuficiencia hepatica", "isquem", "angina",
            "arritmi", "qt", "embarazo", "cirug", "evitar", "perdida de la actividad", "toxicidad",
        ]
    )
    if tipo == "Contraindicación":
        return True, "Contraindicación registrada: consultar con el médico o revisar el contexto clínico antes de dispensar."
    if grado == "Importante" and impacto_alto:
        return True, "Alerta de importancia alta con impacto clínico relevante: valorar derivación o consulta médica."
    return False, ""


def derivacion_fila(tipo: str, grado: str, motivo: str, resumen: str) -> str:
    prio, _ = es_mucha_importancia(
        pd.Series({"Tipo de alerta": tipo, "Grado": grado, "Motivo": motivo, "Resumen del motivo": resumen})
    )
    if prio:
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
        inefectividad = any(k in texto for k in ["reduccion", "descens", "perdida de la actividad", "disminu", "menor eficacia"])
        seguridad = any(k in texto for k in ["hemorrag", "toxic", "arritmi", "hipotension", "miopatia", "aumento de los niveles"])
        if inefectividad and not seguridad:
            return ("RNM · Inefectividad potencial (vía interacción)", resumen, "Revisar posología, separación de tomas o pauta.")
        if seguridad:
            return ("RNM · Inseguridad potencial (vía interacción)", resumen, "Vigilar signos clínicos y valorar consulta médica.")
        return ("PRM · Interacción farmacológica", resumen, "Valorar relevancia clínica y pauta de administración.")
    return ("PRM · Precaución / Condición clínica", resumen, "Comprobar el factor de precaución indicado y vigilar evolución.")


def analizar_bloque(tipo: str, bloque_texto: str) -> dict:
    partes = re.split(r"Crear\s+incidencia|Alerta\s+Revisada", bloque_texto, maxsplit=1, flags=re.IGNORECASE)
    sup = re.sub(
        r"^(?:INTERACCI[ÓO]N|CONTRAINDICACI[ÓO]N|PRECAUCI[ÓO]N|REACCI[ÓO]N\s+ADVERSA|DUPLICIDAD)\s*",
        "",
        partes[0],
        count=1,
        flags=re.IGNORECASE,
    ).strip()
    inf = partes[1] if len(partes) > 1 else ""

    elementos = []
    for linea in sup.split("\n"):
        if linea.strip():
            elementos.extend(separar_elementos_pegados(linea.strip()))

    if tipo in ["Interacción", "Duplicidad"]:
        farmacos = " + ".join(elementos) if elementos else "No especificado"
        if tipo == "Interacción":
            m_ef = re.search(r"\bEFECTO\b\s*(.*?)\s*\bIMPORTANCIA\b", inf, re.IGNORECASE | re.DOTALL)
            motivo = limpiar_ruido(m_ef.group(1)).strip(" :-") if (m_ef and m_ef.group(1).strip()) else "Interacción farmacológica"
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

    motivo_limpio = limpiar_ruido(motivo)
    motivo_fmt = motivo_limpio.capitalize() if motivo_limpio.isupper() else motivo_limpio
    grado = determinar_grado(tipo, motivo_fmt, inf)
    resumen = extraer_resumen(tipo, motivo_fmt, inf)
    return {
        "Tipo de alerta": tipo,
        "Fármacos implicados": limpiar_ruido(farmacos),
        "Motivo": motivo_fmt,
        "Grado": grado,
        "Resumen del motivo": resumen,
        "Derivación al médico": derivacion_fila(tipo, grado, motivo_fmt, resumen),
    }


def extraer_farmacos_de_df(df_act: pd.DataFrame | None) -> list[str]:
    if df_act is None or df_act.empty or "Fármacos implicados" not in df_act.columns:
        return []
    hallados = []
    vistos = set()
    for val in df_act["Fármacos implicados"].dropna():
        for parte in re.split(r"\s*\+\s*", str(val)):
            limpio = parte.strip()
            if limpio and sin_tildes(limpio) not in vistos:
                vistos.add(sin_tildes(limpio))
                hallados.append(limpio)
    return hallados


def parsear_lista_items(texto_libre: str, seleccion: list[str] | None = None) -> list[str]:
    items = []
    vistos = set()
    for sel in seleccion or []:
        s = sel.strip()
        if s and sin_tildes(s) not in vistos:
            vistos.add(sin_tildes(s))
            items.append(s)
    for trozo in re.split(r"[\n,;+]+", texto_libre or ""):
        t = trozo.strip()
        if t and sin_tildes(t) not in vistos:
            vistos.add(sin_tildes(t))
            items.append(t)
    return items


def evaluar_complementos_y_medicacion(medicamentos: list[str], complementos: list[str]) -> list[dict]:
    hallazgos = []
    for comp in complementos:
        c_norm = sin_tildes(comp)
        for regla in REGLAS_COMPLEMENTOS:
            if any(k in c_norm for k in regla["claves_comp"]):
                meds_coincidentes = []
                for med in medicamentos:
                    m_norm = sin_tildes(med)
                    if any(mk in m_norm for mk in regla["claves_med"]):
                        meds_coincidentes.append(med)
                if meds_coincidentes:
                    hallazgos.append(
                        {
                            "complemento": comp,
                            "medicamentos": meds_coincidentes,
                            "nivel": regla["nivel"],
                            "resumen": regla["resumen"],
                            "accion": regla["accion"],
                        }
                    )
    return hallazgos


def formatear_farmacos(cadena: str) -> str:
    partes = [p.strip() for p in cadena.split(" + ") if p.strip()]
    if len(partes) <= 1:
        return html.escape(cadena)
    badges = [
        f'<span class="badge-farmaco" style="background-color: {PATRON_COLORES_MULTI[i % 2]};">{html.escape(f)}</span>'
        for i, f in enumerate(partes)
    ]
    return ' <span style="font-weight:bold;">+</span> '.join(badges)


def renderizar_tabla(sub_df: pd.DataFrame) -> str:
    cols = ["Fármacos implicados", "Motivo", "Grado", "Resumen del motivo", "Derivación al médico"]
    filas = []
    for _, r in sub_df.iterrows():
        g = str(r["Grado"]).lower()
        clase = "fila-importante" if ("importante" in g and "sin" not in g) else ("fila-sin-importancia" if "sin importancia" in g else "fila-media")
        celdas = []
        for c in cols:
            val = str(r[c])
            if c == "Fármacos implicados":
                celdas.append(f"<td>{formatear_farmacos(val)}</td>")
            elif c == "Derivación al médico":
                celdas.append(f'<td><span class="derivacion-pequena">{html.escape(val)}</span></td>')
            else:
                celdas.append(f"<td>{html.escape(val)}</td>")
        filas.append(f'<tr class="{clase}">{"".join(celdas)}</tr>')
    cab = "".join(f"<th>{html.escape(c)}</th>" for c in cols)
    return f'<table class="tabla-nodofarma"><thead><tr>{cab}</tr></thead><tbody>{"".join(filas)}</tbody></table>'


def tandas_visibles() -> list[dict]:
    if es_admin:
        return st.session_state.tandas
    return [t for t in st.session_state.tandas if t["propietario"] == sesion["username"]]


def etiqueta_tanda(t: dict) -> str:
    f_reg = t.get("fecha_hora", "")
    txt = f"{t['nombre']} · {f_reg} · {len(t['df'])} alertas" if t["nombre"] else f"{f_reg} · {len(t['df'])} alertas"
    return f"[{t['nombre_propietario']}] {txt}" if es_admin else txt


def guardar_tanda(df_act: pd.DataFrame, nombre: str):
    ahora = datetime.now()
    tid = f"{sesion['username']}_{ahora.strftime('%Y%m%d%H%M%S%f')}"
    st.session_state.tandas.insert(
        0,
        {
            "id": tid,
            "propietario": sesion["username"],
            "nombre_propietario": sesion["nombre"],
            "nombre": nombre.strip(),
            "fecha_hora": ahora.strftime("%Y-%m-%d %H:%M:%S"),
            "df": df_act.copy().reset_index(drop=True),
        },
    )
    st.session_state.tanda_activa = tid
    guardar_tandas_disco(st.session_state.tandas)


def borrar_de_tanda(tid: str, indices: list[int]):
    for t in st.session_state.tandas:
        if t["id"] == tid:
            rest = t["df"].reset_index(drop=True).drop(index=indices).reset_index(drop=True)
            t["df"] = rest
            if st.session_state.tanda_activa == tid:
                st.session_state.df_alertas = rest.copy()
            guardar_tandas_disco(st.session_state.tandas)
            break


def borrar_activas(indices: list[int]):
    if st.session_state.df_alertas is None or st.session_state.df_alertas.empty:
        return
    rest = st.session_state.df_alertas.reset_index(drop=True).drop(index=indices).reset_index(drop=True)
    st.session_state.df_alertas = rest
    if st.session_state.tanda_activa:
        for t in st.session_state.tandas:
            if t["id"] == st.session_state.tanda_activa:
                t["df"] = rest.copy()
                guardar_tandas_disco(st.session_state.tandas)
                break


def asegurar_datos(raw: str) -> bool:
    if raw.strip():
        bloques = extraer_bloques(raw)
        if not bloques:
            st.error("No se han podido separar las alertas. Revisa los encabezados de NODOFARMA.")
            return False
        st.session_state.df_alertas = pd.DataFrame([analizar_bloque(tp, bt) for tp, bt in bloques]).reset_index(drop=True)
        st.session_state.tanda_activa = None
        return True
    if st.session_state.df_alertas is None or st.session_state.df_alertas.empty:
        st.warning("Primero pega y analiza alertas o carga un CSV.")
        return False
    return True


def limpiar():
    st.session_state.texto_raw = ""
    st.session_state.df_alertas = None
    st.session_state.tanda_activa = None
    st.session_state.vista = "alertas"
    st.session_state.filtro_grado = "Todas"


c_top1, c_top2, c_top3 = st.columns([3.4, 1.3, 1.1])
with c_top1:
    st.title("💊 Analizador de Alertas NODOFARMA")
    st.caption(f"Sesión: **{sesion['nombre']}** ({'Administración' if es_admin else 'Farmacia'})")
with c_top2:
    etiqueta_nav = "⬅️ Volver a alertas" if st.session_state.vista == "complementos" else "🌿 Complementos"
    if st.button(etiqueta_nav, use_container_width=True, key="btn_nav_comp"):
        st.session_state.vista = "alertas" if st.session_state.vista == "complementos" else "complementos"
        st.rerun()
with c_top3:
    if st.button("Cerrar sesión", use_container_width=True):
        st.session_state.sesion = None
        st.session_state.df_alertas = None
        st.session_state.tanda_activa = None
        st.rerun()

if st.session_state.vista == "complementos":
    st.markdown("---")
    st.subheader("🌿 Complementos alimenticios y medicación del paciente")
    st.warning(
        "Aviso orientativo (no fiable al 100 %): el cruce se basa en ingredientes declarados y reglas generales de apoyo clínico. "
        "El etiquetado de complementos puede ser incompleto o variar entre lotes y dosis; contrasta siempre con el contexto clínico del paciente."
    )

    col_m, col_c = st.columns(2)
    with col_m:
        st.markdown("#### 1. Medicación del paciente")
        if st.session_state.df_alertas is not None and not st.session_state.df_alertas.empty:
            if st.button("Importar fármacos de la tanda activa", key="btn_imp_meds"):
                extraidos = extraer_farmacos_de_df(st.session_state.df_alertas)
                if extraidos:
                    actuales = parsear_lista_items(st.session_state.meds_paciente_texto)
                    combinados = actuales + [x for x in extraidos if sin_tildes(x) not in {sin_tildes(a) for a in actuales}]
                    st.session_state.meds_paciente_texto = "\n".join(combinados)
                    st.rerun()
        st.text_area(
            "Escribe los medicamentos (uno por línea o separados por coma):",
            height=150,
            key="meds_paciente_texto",
            placeholder="Ej. Apixaban, Sertralina, Levotiroxina...",
        )

    with col_c:
        st.markdown("#### 2. Complementos alimenticios")
        st.multiselect(
            "Ingredientes / complementos frecuentes:",
            COMPLEMENTOS_COMUNES,
            key="comp_sel_lista",
        )
        st.text_input(
            "Otros complementos o ingredientes (separados por coma):",
            key="comp_extra_texto",
            placeholder="Ej. Ashwagandha, Vitamina D, Berberina...",
        )

    meds_lista = parsear_lista_items(st.session_state.meds_paciente_texto)
    comps_lista = parsear_lista_items(st.session_state.comp_extra_texto, st.session_state.comp_sel_lista)

    st.markdown("---")
    st.markdown("#### 3. Resultado del cruce orientativo")
    if not meds_lista or not comps_lista:
        st.info("Introduce al menos un medicamento y un complemento alimenticio para evaluar si conviene tener cuidado.")
    else:
        hallazgos = evaluar_complementos_y_medicacion(meds_lista, comps_lista)
        if hallazgos:
            for h in hallazgos:
                clase_t = "tarjeta-cuidado-alto" if h["nivel"] == "Cuidado alto" else "tarjeta-cuidado-media"
                meds_txt = ", ".join(h["medicamentos"])
                st.markdown(
                    f'<div class="{clase_t}">'
                    f'<div><strong>{html.escape(h["nivel"])}</strong> · <em>Complemento: {html.escape(h["complemento"])}</em></div>'
                    f'<div><strong>Medicación coincidente:</strong> {html.escape(meds_txt)}</div>'
                    f'<div><strong>Motivo orientativo:</strong> {html.escape(h["resumen"])}</div>'
                    f'<div><small><strong>Qué hacer:</strong> {html.escape(h["accion"])}</small></div>'
                    f"</div>",
                    unsafe_allow_html=True,
                )
        else:
            st.info(
                "No se han detectado coincidencias en la tabla local para estos medicamentos y complementos. "
                "Esto no descarta interacciones menos frecuentes, alergias o precauciones por dosis/estado del paciente."
            )

else:
    if es_admin:
        with st.expander("📊 Resumen por farmacia (44001–44107) y fechas de registro", expanded=False):
            filas_res = []
            for cod, nom in FARMACIAS_44001_44107.items():
                tf = [t for t in st.session_state.tandas if t["propietario"] == cod]
                filas_res.append(
                    {
                        "Código": cod,
                        "Farmacia": nom,
                        "Tandas guardadas": len(tf),
                        "Alertas guardadas": sum(len(t["df"]) for t in tf),
                        "Último registro": max((t.get("fecha_hora", "") for t in tf), default="Sin registros"),
                    }
                )
            df_res = pd.DataFrame(filas_res)
            if st.checkbox("Mostrar solo farmacias con tandas guardadas", value=False, key="chk_res_admin"):
                df_res = df_res[df_res["Tandas guardadas"] > 0]
            st.dataframe(df_res, use_container_width=True, hide_index=True)

    with st.expander("💾 Tandas guardadas y cargar CSV", expanded=False):
        col_h, col_u = st.columns([1.5, 1.3])
        with col_h:
            vis = tandas_visibles()
            if es_admin and vis:
                opts_u = ["Todos"] + sorted({t["nombre_propietario"] for t in vis})
                sel_u = st.selectbox("Filtrar por usuario:", opts_u, key="filt_u_adm")
                if sel_u != "Todos":
                    vis = [t for t in vis if t["nombre_propietario"] == sel_u]
            if vis:
                mapa_t = {etiqueta_tanda(t): t for t in vis}
                etqs = list(mapa_t.keys())
                idx_d = 0
                if st.session_state.tanda_activa:
                    for i_e, e_txt in enumerate(etqs):
                        if mapa_t[e_txt]["id"] == st.session_state.tanda_activa:
                            idx_d = i_e
                            break
                sel_t_etq = st.selectbox("Tandas guardadas:", etqs, index=idx_d, key="sel_t_hist")
                t_sel = mapa_t[sel_t_etq]
                b1, b2 = st.columns([1.2, 1.0])
                with b1:
                    if st.button("Abrir tanda", key="btn_open_t"):
                        st.session_state.tanda_activa = t_sel["id"]
                        st.session_state.df_alertas = t_sel["df"].copy().reset_index(drop=True)
                        st.session_state.vista = "alertas"
                        st.rerun()
                with b2:
                    if st.button("Borrar tanda", key="btn_del_t"):
                        st.session_state.tandas = [t for t in st.session_state.tandas if t["id"] != t_sel["id"]]
                        if st.session_state.tanda_activa == t_sel["id"]:
                            st.session_state.tanda_activa = None
                        guardar_tandas_disco(st.session_state.tandas)
                        st.rerun()

                df_ts = t_sel["df"].reset_index(drop=True)
                st.caption(f"Registrada: {t_sel.get('fecha_hora', '')}")
                if not df_ts.empty:
                    mapa_al_t = {
                        f"#{i + 1} · [{r['Tipo de alerta']}] {r['Fármacos implicados']} — {r['Motivo']} ({r['Grado']})": i
                        for i, r in df_ts.iterrows()
                    }
                    sel_al_t = st.multiselect("Borrar alertas de esta tanda:", list(mapa_al_t.keys()), key=f"ms_t_{t_sel['id']}")
                    if st.button("🗑️ Borrar alertas seleccionadas de la tanda", key="btn_del_al_t"):
                        if sel_al_t:
                            borrar_de_tanda(t_sel["id"], [mapa_al_t[x] for x in sel_al_t])
                            st.rerun()
            else:
                st.caption("No hay tandas guardadas.")

        with col_u:
            up_csv = st.file_uploader("Cargar CSV guardado:", type=["csv"], key="up_csv_file")
            if up_csv is not None:
                try:
                    df_c = pd.read_csv(up_csv, sep=";")
                    req = {"Tipo de alerta", "Fármacos implicados", "Motivo", "Grado", "Resumen del motivo"}
                    if req.issubset(set(df_c.columns)):
                        if "Derivación al médico" not in df_c.columns:
                            df_c["Derivación al médico"] = df_c.apply(
                                lambda r: derivacion_fila(r["Tipo de alerta"], r["Grado"], r["Motivo"], r["Resumen del motivo"]),
                                axis=1,
                            )
                        st.session_state.df_alertas = df_c.reset_index(drop=True)
                        st.session_state.tanda_activa = None
                        st.session_state.vista = "alertas"
                    else:
                        st.error("El CSV no tiene las columnas esperadas.")
                except Exception as exc:
                    st.error(f"Error al leer el CSV: {exc}")

    texto_inp = st.text_area(
        "Pega aquí el texto de las alertas:",
        height=220,
        key="texto_raw",
        placeholder="Pega aquí una o varias alertas copiadas directamente de NODOFARMA...",
    )

    c1, c2, c3, c4, _ = st.columns([1.3, 1.3, 1.5, 1.0, 0.9])
    with c1:
        go_analizar = st.button("Analizar alertas", type="primary", use_container_width=True)
    with c2:
        go_prm = st.button("PRM y RNM", use_container_width=True)
    with c3:
        go_der = st.button("Derivación (principales)", use_container_width=True)
    with c4:
        st.button("Limpiar", on_click=limpiar, use_container_width=True)

    if go_analizar:
        if not texto_inp.strip():
            st.warning("Pega al menos una alerta antes de analizar.")
        else:
            bloques = extraer_bloques(texto_inp)
            if not bloques:
                st.error("No se han podido separar las alertas. Revisa los encabezados de NODOFARMA.")
            else:
                st.session_state.df_alertas = pd.DataFrame([analizar_bloque(tp, bt) for tp, bt in bloques]).reset_index(drop=True)
                st.session_state.tanda_activa = None
                st.session_state.vista = "alertas"

    if go_prm and asegurar_datos(texto_inp):
        st.session_state.vista = "prm_rnm"

    if go_der and asegurar_datos(texto_inp):
        st.session_state.vista = "derivacion"

    df = st.session_state.df_alertas

    if df is not None and not df.empty:
        if st.session_state.vista == "prm_rnm":
            st.markdown("---")
            st.subheader("📋 PRM y RNM")
            if st.button("⬅️ Volver a las alertas"):
                st.session_state.vista = "alertas"
                st.rerun()
            prm_list, rnm_list = [], []
            for _, fila in df.iterrows():
                cat, det, acc = clasificar_prm_rnm(fila)
                item = {
                    "cat": cat,
                    "tipo": str(fila["Tipo de alerta"]),
                    "farmacos": str(fila["Fármacos implicados"]),
                    "motivo": str(fila["Motivo"]),
                    "grado": str(fila["Grado"]),
                    "det": det,
                    "acc": acc,
                }
                (prm_list if cat.startswith("PRM") else rnm_list).append(item)
            with st.expander(f"PRM ({len(prm_list)})", expanded=True):
                for it in prm_list:
                    st.markdown(
                        f'<div class="tarjeta-prmrnm"><div><strong>{html.escape(it["cat"])}</strong> · <em>{html.escape(it["tipo"])} ({html.escape(it["grado"])})</em></div>'
                        f'<div><strong>Fármacos / Motivo:</strong> {html.escape(it["farmacos"])} — {html.escape(it["motivo"])}</div>'
                        f'<div><strong>Detalle:</strong> {html.escape(it["det"])}</div>'
                        f'<div><small><strong>Revisión sugerida:</strong> {html.escape(it["acc"])}</small></div></div>',
                        unsafe_allow_html=True,
                    )
            with st.expander(f"RNM ({len(rnm_list)})", expanded=True):
                for it in rnm_list:
                    st.markdown(
                        f'<div class="tarjeta-prmrnm"><div><strong>{html.escape(it["cat"])}</strong> · <em>{html.escape(it["tipo"])} ({html.escape(it["grado"])})</em></div>'
                        f'<div><strong>Fármacos / Motivo:</strong> {html.escape(it["farmacos"])} — {html.escape(it["motivo"])}</div>'
                        f'<div><strong>Detalle:</strong> {html.escape(it["det"])}</div>'
                        f'<div><small><strong>Revisión sugerida:</strong> {html.escape(it["acc"])}</small></div></div>',
                        unsafe_allow_html=True,
                    )

        elif st.session_state.vista == "derivacion":
            st.markdown("---")
            st.subheader("🚨 Principales para derivación (mucha importancia)")
            if st.button("⬅️ Volver a las alertas"):
                st.session_state.vista = "alertas"
                st.rerun()
            prio_items = []
            for _, fila in df.iterrows():
                ok, ori = es_mucha_importancia(fila)
                if ok:
                    prio_items.append(
                        {
                            "tipo": str(fila["Tipo de alerta"]),
                            "farmacos": str(fila["Fármacos implicados"]),
                            "motivo": str(fila["Motivo"]),
                            "grado": str(fila["Grado"]),
                            "resumen": str(fila["Resumen del motivo"]),
                            "ori": ori,
                        }
                    )
            if prio_items:
                for it in prio_items:
                    st.markdown(
                        f'<div class="tarjeta-derivacion"><div><strong>{html.escape(it["tipo"])}</strong> · <em>Grado: {html.escape(it["grado"])}</em></div>'
                        f'<div><strong>Fármacos / Motivo:</strong> {html.escape(it["farmacos"])} — {html.escape(it["motivo"])}</div>'
                        f'<div><strong>Resumen:</strong> {html.escape(it["resumen"])}</div>'
                        f'<div><small>{html.escape(it["ori"])}</small></div></div>',
                        unsafe_allow_html=True,
                    )
            else:
                st.info("No hay alertas de máxima importancia para derivar en esta tanda.")

        else:
            st.success(f"Alertas generadas: **{len(df)}**")
            m1, m2, m3, m4 = st.columns(4)
            m1.metric("Total alertas", len(df))
            m2.metric("Importante", int((df["Grado"] == "Importante").sum()))
            m3.metric("Media", int((df["Grado"] == "Media").sum()))
            m4.metric("Sin importancia", int((df["Grado"] == "Sin importancia").sum()))

            st.selectbox("Filtrar por grado:", ["Todas", "Importante", "Media", "Sin importancia"], key="filtro_grado")
            df_f = df if st.session_state.filtro_grado == "Todas" else df[df["Grado"] == st.session_state.filtro_grado]

            st.markdown(
                '<div class="leyenda-container"><strong>Leyenda de colores:</strong>'
                '<span><span class="caja-color" style="background-color: #FADBD8;"></span>Alerta importante</span>'
                '<span><span class="caja-color" style="background-color: #FCF3CF;"></span>Alerta media</span>'
                '<span><span class="caja-color" style="background-color: #D4EFDF;"></span>Alerta sin importancia</span></div>',
                unsafe_allow_html=True,
            )

            if df_f.empty:
                st.info(f"No hay alertas con grado '{st.session_state.filtro_grado}'.")
            else:
                tipos_p = [t for t in ORDEN_TIPOS if (df_f["Tipo de alerta"] == t).any()]
                otros_t = [t for t in df_f["Tipo de alerta"].unique() if t not in ORDEN_TIPOS]
                for tg in tipos_p + otros_t:
                    sub = df_f[df_f["Tipo de alerta"] == tg]
                    with st.expander(f"{tg} ({len(sub)})", expanded=True):
                        st.markdown(renderizar_tabla(sub), unsafe_allow_html=True)

            with st.expander("🗑️ Borrar alertas de la tanda actual", expanded=False):
                mapa_act = {
                    f"#{i + 1} · [{r['Tipo de alerta']}] {r['Fármacos implicados']} — {r['Motivo']} ({r['Grado']})": i
                    for i, r in df.reset_index(drop=True).iterrows()
                }
                sel_del = st.multiselect("Selecciona alertas a eliminar:", list(mapa_act.keys()), key="ms_del_act")
                if st.button("🗑️ Eliminar seleccionadas", key="btn_del_act"):
                    if sel_del:
                        borrar_activas([mapa_act[x] for x in sel_del])
                        st.rerun()

            g1, g2, g3, _ = st.columns([1.8, 1.2, 1.5, 1.5])
            with g1:
                nom_t = st.text_input("Nombre de la tanda:", placeholder="Ej. Mostrador mañana...", label_visibility="collapsed", key="nom_t_inp")
            with g2:
                if st.button("💾 Guardar tanda", use_container_width=True):
                    guardar_tanda(df, nom_t)
                    st.toast("Tanda guardada.")
            with g3:
                st.download_button(
                    label="📥 Descargar CSV",
                    data=df.to_csv(index=False, sep=";").encode("utf-8-sig"),
                    file_name="alertas_nodofarma.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
