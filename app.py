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
        es_dislipemia = "dislipem" in m_low
        es_hiperuricemia = "hiperuricem" in m_low

        if "bisoprolol" in f_low:
            if es_angina_o_ci:
                return f"No conviene suspender {etiqueta_f} de forma brusca por riesgo de rebote o empeoramiento de la angina.{nota}"
            if es_diabetes:
                return f"Con {etiqueta_f} en diabetes, ten presente que puede enmascarar síntomas de hipoglucemia (como las palpitaciones), salvo el sudor.{nota}"
            if es_cirugia:
                return f"Si hay cirugía programada, la retirada o mantenimiento de {etiqueta_f} debe pautarse con el médico (habitualmente con margen previo si se interrumpe).{nota}"
            if es_depresion:
                return f"Conviene observar el estado anímico al iniciar o ajustar {etiqueta_f} y consultar si aparece decaimiento o empeoramiento.{nota}"

        if "nitrofix" in f_low:
            return f"Al usar {etiqueta_f} en patología isquémica, vigila mareos, hipotensión o cefalea al inicio y el seguimiento si hay infarto o insuficiencia cardíaca recientes.{nota}"

        if "furosemida" in f_low:
            if es_angina_o_ci:
                return f"Con {etiqueta_f}, evita bajadas bruscas de tensión o deshidratación que comprometan el riego coronario.{nota}"
            if es_diabetes:
                return f"Vigila hidratación, electrolitos y control glucémico con {etiqueta_f}, adaptando líquidos y sal según indicación médica.{nota}"
            if es_hiperuricemia:
                return f"{etiqueta_f.capitalize()} puede elevar el ácido úrico; pregunta si el paciente tiene antecedentes de gota o molestias articulares.{nota}"
            if es_dislipemia:
                return f"En dislipemia con {etiqueta_f}, conviene revisar el control metabólico general y confirmar que no haya deterioro renal asociado.{nota}"

        if "metamizol" in f_low and es_angina_o_ci:
            return f"Con {etiqueta_f} en enfermedad coronaria o angina, vigila posibles bajadas de tensión o inestabilidad circulatoria y el estado renal/hepático.{nota}"

        if "alendronico" in f_low:
            if es_dolor:
                return f"Comprueba que {etiqueta_f} se toma en ayunas con un vaso lleno de agua y sin tumbarse después; si hay ardor, dolor al tragar o dolor torácico, consulta al médico.{nota}"
            if es_diabetes:
                return f"Mantén la pauta de toma esofágica correcta de {etiqueta_f} y revisa si hay molestias digestivas o cambios en el control glucémico.{nota}"

        if "alipza" in f_low and es_dolor:
            return f"Si el dolor que aparece con {etiqueta_f} es muscular, debilidad o calambres (sobre todo con fiebre o malestar), conviene valorar niveles de CPK y consultar.{nota}"

        if "trajenta" in f_low:
            if es_diabetes:
                return f"Con {etiqueta_f}, revisa el control glucémico —especialmente si hay cirugía o cuadros agudos— y recuerda que no sustituye a la insulina en diabetes tipo 1.{nota}"
            if es_dolor:
                return f"Si el dolor con {etiqueta_f} es abdominal intenso y persistente (a veces hacia la espalda), conviene descartar pancreatitis y consultar al médico.{nota}"

        if "eliquis" in f_low:
            if es_cirugia:
                return f"Ante cirugía con {etiqueta_f}, debe planificarse con el médico la pausa previa (24–48 h según sangrado del procedimiento) y la reanudación.{nota}"
            if es_hta:
                return f"Mantener bien controlada la presión arterial con {etiqueta_f} es clave para reducir el riesgo de sangrado; vigila hematomas o sangrados.{nota}"

        if "citalopram" in f_low:
            if es_diabetes:
                return f"Con {etiqueta_f} en diabetes, vigila fluctuaciones de glucemia (hipo o hiperglucemia) al iniciar o cambiar dosis.{nota}"
            if es_angina_o_ci:
                return f"En cardiopatía isquémica con {etiqueta_f}, ten en cuenta el riesgo de prolongación del QT y vigila palpitaciones, mareos o síntomas cardíacos.{nota}"

        if es_hta:
            return f"Revisa el control de la presión arterial y la tolerancia a {etiqueta_f}, vigilando mareos, cansancio o subidas tensionales.{nota}"

        return f"Valora el estado actual del paciente respecto a {motivo_txt} y si hay síntomas nuevos o dudas con {etiqueta_f}.{nota}"

    if tipo == "Reacción adversa":
        es_critica_ram = any(
            k in f"{m_low} {c_low}"
            for k in ["anafilax", "shock anafilactico", "angioedema", "stevens-johnson", "necrolisis epidermica", "agranulocitosis", "rabdomiolisis"]
        )
        if es_critica_ram:
            return (
                f"Precaución alta con {etiqueta_f} ({motivo_txt}): si aparecen síntomas compatibles o empeoramiento agudo, consultar o derivar de inmediato.{nota}"
            )
        return frase_ram_directa(etiqueta_f, motivo_txt, m_low, f_low, c_low)

    bloques_imp = re.findall(
        r"\bIMPORTANCIA\b\s*(.*?)(?=\s*\b(?:IMPORTANCIA|MECANISMO|EVIDENCIAS|REFERENCIAS)\b|$)",
        cuerpo_sin_corchetes,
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
        for s in re.split(r"\s+-\s+", " " + cuerpo_sin_corchetes)
        if s.strip()
    ]
    if tiene_motivo:
        claves = [
            re.sub(r"[^a-z]", "", sin_tildes(p))
            for p in motivo_limpio.split()
            if len(re.sub(r"[^a-z]", "", sin_tildes(p))) >= 4
        ]
        for clave in claves:
            for sec in secciones:
                if clave and clave in sin_tildes(sec):
                    return sintetizar_con_motivo(sec, motivo_limpio)

    if len(cuerpo_sin_corchetes) > 25:
        resumen_texto = sintetizar_con_motivo(cuerpo_sin_corchetes, motivo_limpio)
        return (
            f"Esta alerta corresponde a {etiqueta_f} por {motivo_txt}. "
            f"En resumen, {resumen_texto[0].lower() + resumen_texto[1:]}"
        )

    return f"Alerta de {tipo.lower()} por {motivo_txt}."


def determinar_grado(tipo: str, motivo: str, cuerpo: str) -> str:
    m_low = sin_tildes(motivo)
    c_low = sin_tildes(cuerpo)
    todo_low = f"{m_low} {c_low}"

    frases_habituales_seguras = [
        "frecuentemente utilizada en clinica",
        "frecuentemente utilizados en clinica",
        "amplia experiencia clinica",
        "bastante segura",
        "bien tolerada",
        "uso habitual",
        "asociacion habitual",
        "sin significacion clinica",
        "poco significativo",
        "riesgo bajo",
    ]
    if tipo in ["Interacción", "Precaución"] and any(f in todo_low for f in frases_habituales_seguras):
        return "Sin importancia"

    m_imp = re.search(
        r"\bIMPORTANCIA\b\s*(.*?)(?=\s*\b(?:MECANISMO|EVIDENCIAS|REFERENCIAS)\b|$)",
        c_low,
    )
    imp_txt = m_imp.group(1) if m_imp else ""

    if imp_txt:
        if any(p in imp_txt for p in ["sin significacion", "poco significativo", "minima", "baja"]):
            return "Sin importancia"
        if "leve" in imp_txt:
            return "Leve"
        if any(p in imp_txt for p in ["moderad", "media"]):
            return "Media"
        if any(p in imp_txt for p in ["muy grave", "mortal", "alta", "contraindicada"]):
            return "Importante"

    if tipo == "Contraindicación":
        graves_ci = [
            "hipersensibilidad", "alergia", "embarazo", "lactancia",
            "hemorragia activa", "insuficiencia renal grave", "insuficiencia hepatica grave",
            "anafilax", "angioedema", "ulcera peptica activa", "shock",
        ]
        if any(p in todo_low for p in graves_ci):
            return "Importante"
        return "Media"

    if tipo == "Reacción adversa":
        if any(
            p in c_low
            for p in ["anafilax", "shock anafilactico", "angioedema", "stevens-johnson", "necrolisis epidermica", "agranulocitosis", "rabdomiolisis"]
        ):
            return "Importante"
        return "Media"

    if tipo == "Interacción":
        riesgos_graves = [
            "riesgo de hemorragia grave", "hemorragia digestiva", "arritmia ventricular",
            "torsades", "prolongacion del qt", "rabdomiolisis", "hiperpotasemia grave",
            "depresion respiratoria", "sindrome serotoninergico", "toxicidad grave",
            "contraindicada la asociacion",
        ]
        if any(p in todo_low for p in riesgos_graves):
            return "Importante"
        if any(p in c_low for p in ["relevancia leve", "importancia leve", "interaccion leve"]):
            return "Leve"
        return "Media"

    if tipo == "Duplicidad":
        return "Media"

    if any(p in m_low for p in ["embarazo", "insuficiencia renal grave", "insuficiencia hepatica grave"]):
        return "Importante"
    if tipo == "Precaución":
        return "Leve"
    return "Media"


def es_mucha_importancia(row: pd.Series) -> tuple[bool, str]:
    tipo = str(row["Tipo de alerta"])
    grado = str(row["Grado"])
    if grado != "Importante":
        return False, ""
    if tipo == "Contraindicación":
        return True, "Contraindicación de relevancia alta: revisar situación clínica o consultar con el médico antes de dispensar."
    return True, "Alerta de importancia alta con impacto clínico relevante: valorar derivación o consulta médica."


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
    farmacos_limpios = limpiar_ruido(farmacos)
    grado = determinar_grado(tipo, motivo_fmt, inf)
    resumen = extraer_resumen(tipo, motivo_fmt, inf, farmacos=farmacos_limpios)
    return {
        "Tipo de alerta": tipo,
        "Fármacos implicados": farmacos_limpios,
        "Motivo": motivo_fmt,
        "Grado": grado,
        "Resumen del motivo": resumen,
        "Derivación al médico": derivacion_fila(tipo, grado, motivo_fmt, resumen),
    }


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
    cols = [
        "Tipo de alerta",
        "Fármacos implicados",
        "Motivo",
        "Grado",
        "Resumen del motivo",
        "Derivación al médico",
    ]
    filas = []
    for _, r in sub_df.iterrows():
        g = str(r["Grado"]).lower()
        if "importante" in g and "sin" not in g:
            clase = "fila-importante"
        elif "leve" in g:
            clase = "fila-leve"
        elif "sin importancia" in g:
            clase = "fila-sin-importancia"
        else:
            clase = "fila-media"
        celdas = []
        for c in cols:
            val = str(r.get(c, ""))
            if c == "Tipo de alerta":
                celdas.append(f"<td><strong>{html.escape(val)}</strong></td>")
            elif c == "Fármacos implicados":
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
                st.session_state
