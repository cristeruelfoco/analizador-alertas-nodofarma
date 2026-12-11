import html
import json
import re
from datetime import datetime
from pathlib import Path
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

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
    tipo = str(row.get("Tipo de alerta", ""))
    grado = str(row.get("Grado", ""))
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
    tipo = str(row.get("Tipo de alerta", ""))
    resumen = str(row.get("Resumen del motivo", ""))
    texto = sin_tildes(f"{tipo} {row.get('Motivo', '')} {resumen}")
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
    partes = [p.strip() for p in str(cadena or "").split(" + ") if p.strip()]
    if len(partes) <= 1:
        return html.escape(str(cadena or ""))
    badges = [
        f'<span class="badge-farmaco" style="background-color: {PATRON_COLORES_MULTI[i % 2]};">{html.escape(f)}</span>'
        for i, f in enumerate(partes)
    ]
    return ' <span style="font-weight:bold;">+</span> '.join(badges)


def estilo_por_grado(grado: str) -> tuple[str, str]:
    g = str(grado or "").lower()
    if "importante" in g and "sin" not in g:
        return "#FADBD8", "#C0392B"
    if "leve" in g:
        return "#EBF5FB", "#2471A3"
    if "sin importancia" in g:
        return "#D4EFDF", "#1E8449"
    return "#FCF3CF", "#B7950B"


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
        g = str(r.get("Grado", "")).lower()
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


def generar_html_imprimible(df_imprimir: pd.DataFrame, titulo_usuario: str) -> str:
    bloques_html = []
    tipos_p = [t for t in ORDEN_TIPOS if (df_imprimir["Tipo de alerta"] == t).any()]
    otros_t = [t for t in df_imprimir["Tipo de alerta"].unique() if t not in ORDEN_TIPOS]
    for tg in tipos_p + otros_t:
        sub = df_imprimir[df_imprimir["Tipo de alerta"] == tg]
        bloques_html.append(f"<h3>{html.escape(tg)} ({len(sub)})</h3>{renderizar_tabla(sub)}")
    fecha_txt = datetime.now().strftime("%d/%m/%Y %H:%M")
    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<title>Alertas NODOFARMA</title>
<style>
  @page {{ size: landscape; margin: 12mm; }}
  body {{
    font-family: Arial, sans-serif;
    color: #1f2937;
    margin: 0;
    padding: 16px;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}
  h2 {{ margin: 0 0 4px 0; }}
  .subtitulo {{ font-size: 13px; color: #4b5563; margin-bottom: 12px; }}
  .leyenda-container {{
    display: flex;
    flex-wrap: wrap;
    gap: 18px;
    align-items: center;
    margin-bottom: 14px;
    padding: 8px 12px;
    background-color: #f8f9fa;
    border-radius: 6px;
    border: 1px solid #d1d5db;
    font-size: 13px;
  }}
  .caja-color {{
    display: inline-block;
    width: 14px;
    height: 14px;
    border-radius: 3px;
    margin-right: 6px;
    vertical-align: middle;
    border: 1px solid #9ca3af;
  }}
  .tabla-nodofarma {{
    width: 100%;
    border-collapse: collapse;
    font-size: 12.5px;
    margin-bottom: 16px;
    page-break-inside: auto;
  }}
  .tabla-nodofarma tr {{ page-break-inside: avoid; }}
  .tabla-nodofarma th {{
    background-color: #2c3e50 !important;
    color: #ffffff !important;
    text-align: left;
    padding: 8px 10px;
    border: 1px solid #9ca3af;
  }}
  .tabla-nodofarma td {{
    padding: 8px 10px;
    border: 1px solid #9ca3af;
    vertical-align: top;
    word-break: break-word;
  }}
  .fila-importante {{ background-color: #FADBD8 !important; }}
  .fila-media {{ background-color: #FCF3CF !important; }}
  .fila-leve {{ background-color: #EBF5FB !important; }}
  .fila-sin-importancia {{ background-color: #D4EFDF !important; }}
  .badge-farmaco {{
    display: inline-block;
    padding: 2px 6px;
    margin: 1px;
    border-radius: 4px;
    font-size: 12px;
    font-weight: 600;
    border: 1px solid rgba(0,0,0,0.18);
  }}
  .derivacion-pequena {{ font-size: 11.5px; color: #374151; }}
  .barra-no-print {{
    margin-bottom: 14px;
    padding: 10px 14px;
    background: #eef2ff;
    border: 1px solid #c7d2fe;
    border-radius: 6px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  .btn-print {{
    background: #1F618D;
    color: white;
    border: none;
    padding: 8px 14px;
    border-radius: 5px;
    font-weight: bold;
    cursor: pointer;
  }}
  @media print {{
    .barra-no-print {{ display: none !important; }}
  }}
</style>
</head>
<body>
  <div class="barra-no-print">
    <span><strong>Vista lista para PDF:</strong> en la ventana de impresión elige <em>"Guardar como PDF"</em>.</span>
    <button class="btn-print" onclick="window.print()">🖨️ Imprimir / Guardar PDF</button>
  </div>
  <h2>💊 Informe de Alertas NODOFARMA</h2>
  <div class="subtitulo">Farmacia / Usuario: <strong>{html.escape(titulo_usuario)}</strong> · Fecha: {fecha_txt} · Total alertas: {len(df_imprimir)}</div>
  <div class="leyenda-container">
    <strong>Leyenda:</strong>
    <span><span class="caja-color" style="background-color: #FADBD8;"></span>Importante</span>
    <span><span class="caja-color" style="background-color: #FCF3CF;"></span>Media</span>
    <span><span class="caja-color" style="background-color: #EBF5FB;"></span>Leve</span>
    <span><span class="caja-color" style="background-color: #D4EFDF;"></span>Sin importancia</span>
  </div>
  {"".join(bloques_html)}
</body>
</html>"""


def renderizar_app():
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
    if "mostrar_vista_pdf" not in st.session_state:
        st.session_state.mostrar_vista_pdf = False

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
            .tarjeta-coloreada {
                padding: 12px 16px;
                border-radius: 6px;
                margin-bottom: 10px;
                color: #1f2937;
            }
            [data-testid="stHorizontalBlock"] {
                align-items: center !important;
            }
            [data-testid="stHorizontalBlock"] button {
                white-space: nowrap !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    def tandas_visibles() -> list[dict]:
        tandas_actuales = st.session_state.get("tandas", [])
        if not isinstance(tandas_actuales, list):
            return []
        if es_admin:
            return tandas_actuales
        usuario_actual = sesion.get("username", "")
        return [t for t in tandas_actuales if isinstance(t, dict) and t.get("propietario") == usuario_actual]

    def etiqueta_tanda(t: dict) -> str:
        f_reg = t.get("fecha_hora", "")
        df_t = t.get("df")
        n_al = len(df_t) if isinstance(df_t, pd.DataFrame) else 0
        nom_t = t.get("nombre", "")
        txt = f"{nom_t} · {f_reg} · {n_al} alertas" if nom_t else f"{f_reg} · {n_al} alertas"
        prop = t.get("nombre_propietario") or t.get("propietario") or "Usuario"
        return f"[{prop}] {txt}" if es_admin else txt

    def guardar_tanda(df_act: pd.DataFrame, nombre: str):
        ahora = datetime.now()
        tid = f"{sesion.get('username', 'USR')}_{ahora.strftime('%Y%m%d%H%M%S%f')}"
        st.session_state.tandas.insert(
            0,
            {
                "id": tid,
                "propietario": sesion.get("username", ""),
                "nombre_propietario": sesion.get("nombre", ""),
                "nombre": str(nombre or "").strip(),
                "fecha_hora": ahora.strftime("%Y-%m-%d %H:%M:%S"),
                "df": df_act.copy().reset_index(drop=True),
            },
        )
        st.session_state.tanda_activa = tid
        guardar_tandas_disco(st.session_state.tandas)

    def borrar_de_tanda(tid: str, indices: list[int]):
        for t in st.session_state.tandas:
            if t.get("id") == tid and isinstance(t.get("df"), pd.DataFrame):
                rest = t["df"].reset_index(drop=True).drop(index=indices, errors="ignore").reset_index(drop=True)
                t["df"] = rest
                if st.session_state.tanda_activa == tid:
                    st.session_state.df_alertas = rest.copy()
                guardar_tandas_disco(st.session_state.tandas)
                break

    def borrar_activas(indices: list[int]):
        if st.session_state.df_alertas is None or st.session_state.df_alertas.empty:
            return
        rest = st.session_state.df_alertas.reset_index(drop=True).drop(index=indices, errors="ignore").reset_index(drop=True)
        st.session_state.df_alertas = rest
        if st.session_state.tanda_activa:
            for t in st.session_state.tandas:
                if t.get("id") == st.session_state.tanda_activa:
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
        st.session_state.mostrar_vista_pdf = False

    c_top1, c_top2 = st.columns([4.2, 1.3])
    with c_top1:
        st.title("💊 Analizador de Alertas NODOFARMA")
        st.caption(f"Sesión: **{sesion.get('nombre', '')}** ({'Administración' if es_admin else 'Farmacia'})")
    with c_top2:
        if st.button("Cerrar sesión", use_container_width=True, key="btn_cerrar_sesion"):
            st.session_state.sesion = None
            st.session_state.df_alertas = None
            st.session_state.tanda_activa = None
            st.rerun()

    if es_admin:
        with st.expander("📊 Resumen por farmacia (44001–44107) y fechas de registro", expanded=False):
            filas_res = []
            for cod, nom in FARMACIAS_44001_44107.items():
                tf = [t for t in st.session_state.tandas if isinstance(t, dict) and t.get("propietario") == cod]
                filas_res.append(
                    {
                        "Código": cod,
                        "Farmacia": nom,
                        "Tandas guardadas": len(tf),
                        "Alertas guardadas": sum(len(t["df"]) for t in tf if isinstance(t.get("df"), pd.DataFrame)),
                        "Último registro": max((t.get("fecha_hora", "") for t in tf if t.get("fecha_hora")), default="Sin registros"),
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
                opts_u = ["Todos"] + sorted({t.get("nombre_propietario") or t.get("propietario") or "Usuario" for t in vis})
                sel_u = st.selectbox("Filtrar por usuario:", opts_u, key="filt_u_adm")
                if sel_u != "Todos":
                    vis = [t for t in vis if (t.get("nombre_propietario") or t.get("propietario") or "Usuario") == sel_u]
            if vis:
                mapa_t = {etiqueta_tanda(t): t for t in vis}
                etqs = list(mapa_t.keys())
                idx_d = 0
                if st.session_state.tanda_activa:
                    for i_e, e_txt in enumerate(etqs):
                        if mapa_t[e_txt].get("id") == st.session_state.tanda_activa:
                            idx_d = i_e
                            break
                sel_t_etq = st.selectbox("Tandas guardadas:", etqs, index=idx_d, key="sel_t_hist")
                t_sel = mapa_t[sel_t_etq]
                b1, b2 = st.columns([1.2, 1.0])
                with b1:
                    if st.button("Abrir tanda", key="btn_open_t"):
                        st.session_state.tanda_activa = t_sel.get("id")
                        df_copia = t_sel.get("df")
                        st.session_state.df_alertas = df_copia.copy().reset_index(drop=True) if isinstance(df_copia, pd.DataFrame) else pd.DataFrame()
                        st.session_state.vista = "alertas"
                        st.rerun()
                with b2:
                    if st.button("Borrar tanda", key="btn_del_t"):
                        tid_borrar = t_sel.get("id")
                        st.session_state.tandas = [t for t in st.session_state.tandas if t.get("id") != tid_borrar]
                        if st.session_state.tanda_activa == tid_borrar:
                            st.session_state.tanda_activa = None
                        guardar_tandas_disco(st.session_state.tandas)
                        st.rerun()

                df_ts = t_sel.get("df")
                df_ts = df_ts.reset_index(drop=True) if isinstance(df_ts, pd.DataFrame) else pd.DataFrame()
                st.caption(f"Registrada: {t_sel.get('fecha_hora', '')}")
                if not df_ts.empty:
                    mapa_al_t = {
                        f"#{i + 1} · [{r.get('Tipo de alerta', '')}] {r.get('Fármacos implicados', '')} — {r.get('Motivo', '')} ({r.get('Grado', '')})": i
                        for i, r in df_ts.iterrows()
                    }
                    sel_al_t = st.multiselect("Borrar alertas de esta tanda:", list(mapa_al_t.keys()), key=f"ms_t_{t_sel.get('id', 'sel')}")
                    if st.button("🗑️ Borrar alertas seleccionadas de la tanda", key="btn_del_al_t"):
                        if sel_al_t:
                            borrar_de_tanda(t_sel.get("id", ""), [mapa_al_t[x] for x in sel_al_t])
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

    c1, c2, c3, c4 = st.columns([1.4, 1.3, 1.8, 1.1])
    with c1:
        go_analizar = st.button("Analizar alertas", type="primary", use_container_width=True)
    with c2:
        go_prm = st.button("PRM y RNM", use_container_width=True)
    with c3:
        go_der = st.button("Derivación (principales)", use_container_width=True)
    with c4:
        st.button("Limpiar", on_click=limpiar, use_container_width=True)

    components.html(
        """
        <script>
        (function() {
            const doc = window.parent.document;
            const estilos = [
                { texto: "PRM y RNM", bg: "#1F618D", hover: "#154360", border: "#154360" },
                { texto: "Derivación (principales)", bg: "#1E8449", hover: "#145A32", border: "#145A32" }
            ];
            function aplicarColores() {
                const botones = doc.querySelectorAll('button');
                botones.forEach(btn => {
                    const txt = (btn.innerText || "").trim();
                    const cfg = estilos.find(e => e.texto === txt);
                    if (!cfg) return;
                    btn.style.setProperty("background-color", cfg.bg, "important");
                    btn.style.setProperty("background", cfg.bg, "important");
                    btn.style.setProperty("color", "#FFFFFF", "important");
                    btn.style.setProperty("border", "1px solid " + cfg.border, "important");
                    btn.style.setProperty("font-weight", "600", "important");
                    if (!btn.dataset.colorBind) {
                        btn.dataset.colorBind = "1";
                        btn.addEventListener("mouseenter", () => {
                            btn.style.setProperty("background-color", cfg.hover, "important");
                            btn.style.setProperty("background", cfg.hover, "important");
                            btn.style.setProperty("color", "#FFFFFF", "important");
                        });
                        btn.addEventListener("mouseleave", () => {
                            btn.style.setProperty("background-color", cfg.bg, "important");
                            btn.style.setProperty("background", cfg.bg, "important");
                            btn.style.setProperty("color", "#FFFFFF", "important");
                        });
                    }
                });
            }
            aplicarColores();
            const observer = new MutationObserver(aplicarColores);
            observer.observe(doc.body, { childList: true, subtree: true });
            setTimeout(() => observer.disconnect(), 10000);
        })();
        </script>
        """,
        height=0,
    )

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
                bg_c, bd_c = estilo_por_grado(fila.get("Grado", ""))
                item = {
                    "cat": cat,
                    "tipo": str(fila.get("Tipo de alerta", "")),
                    "farmacos": str(fila.get("Fármacos implicados", "")),
                    "motivo": str(fila.get("Motivo", "")),
                    "grado": str(fila.get("Grado", "")),
                    "det": det,
                    "acc": acc,
                    "bg": bg_c,
                    "bd": bd_c,
                }
                (prm_list if cat.startswith("PRM") else rnm_list).append(item)
            with st.expander(f"PRM ({len(prm_list)})", expanded=True):
                for it in prm_list:
                    st.markdown(
                        f'<div class="tarjeta-coloreada" style="background-color: {it["bg"]}; border-left: 5px solid {it["bd"]};">'
                        f'<div><strong>{html.escape(it["cat"])}</strong> · <em>{html.escape(it["tipo"])} ({html.escape(it["grado"])})</em></div>'
                        f'<div><strong>Fármacos / Motivo:</strong> {formatear_farmacos(it["farmacos"])} — {html.escape(it["motivo"])}</div>'
                        f'<div><strong>Detalle:</strong> {html.escape(it["det"])}</div>'
                        f'<div><small><strong>Revisión sugerida:</strong> {html.escape(it["acc"])}</small></div></div>',
                        unsafe_allow_html=True,
                    )
            with st.expander(f"RNM ({len(rnm_list)})", expanded=True):
                for it in rnm_list:
                    st.markdown(
                        f'<div class="tarjeta-coloreada" style="background-color: {it["bg"]}; border-left: 5px solid {it["bd"]};">'
                        f'<div><strong>{html.escape(it["cat"])}</strong> · <em>{html.escape(it["tipo"])} ({html.escape(it["grado"])})</em></div>'
                        f'<div><strong>Fármacos / Motivo:</strong> {formatear_farmacos(it["farmacos"])} — {html.escape(it["motivo"])}</div>'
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
                    bg_c, bd_c = estilo_por_grado(fila.get("Grado", ""))
                    prio_items.append(
                        {
                            "tipo": str(fila.get("Tipo de alerta", "")),
                            "farmacos": str(fila.get("Fármacos implicados", "")),
                            "motivo": str(fila.get("Motivo", "")),
                            "grado": str(fila.get("Grado", "")),
                            "resumen": str(fila.get("Resumen del motivo", "")),
                            "ori": ori,
                            "bg": bg_c,
                            "bd": bd_c,
                        }
                    )
            if prio_items:
                for it in prio_items:
                    st.markdown(
                        f'<div class="tarjeta-coloreada" style="background-color: {it["bg"]}; border-left: 5px solid {it["bd"]};">'
                        f'<div><strong>{html.escape(it["tipo"])}</strong> · <em>Grado: {html.escape(it["grado"])}</em></div>'
                        f'<div><strong>Fármacos / Motivo:</strong> {formatear_farmacos(it["farmacos"])} — {html.escape(it["motivo"])}</div>'
                        f'<div><strong>Resumen:</strong> {html.escape(it["resumen"])}</div>'
                        f'<div><small>{html.escape(it["ori"])}</small></div></div>',
                        unsafe_allow_html=True,
                    )
            else:
                st.info("No hay alertas de máxima importancia para derivar en esta tanda.")

        else:
            st.success(f"Alertas generadas: **{len(df)}**")
            m1, m2, m3, m4, m5 = st.columns(5)
            m1.metric("Total alertas", len(df))
            m2.metric("Importante", int((df["Grado"] == "Importante").sum()))
            m3.metric("Media", int((df["Grado"] == "Media").sum()))
            m4.metric("Leve", int((df["Grado"] == "Leve").sum()))
            m5.metric("Sin importancia", int((df["Grado"] == "Sin importancia").sum()))

            st.selectbox("Filtrar por grado:", ["Todas", "Importante", "Media", "Leve", "Sin importancia"], key="filtro_grado")
            df_f = df if st.session_state.filtro_grado == "Todas" else df[df["Grado"] == st.session_state.filtro_grado]

            st.markdown(
                '<div class="leyenda-container"><strong>Leyenda de colores:</strong>'
                '<span><span class="caja-color" style="background-color: #FADBD8;"></span>Importante</span>'
                '<span><span class="caja-color" style="background-color: #FCF3CF;"></span>Media</span>'
                '<span><span class="caja-color" style="background-color: #EBF5FB;"></span>Leve</span>'
                '<span><span class="caja-color" style="background-color: #D4EFDF;"></span>Sin importancia</span></div>',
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
                    f"#{i + 1} · [{r.get('Tipo de alerta', '')}] {r.get('Fármacos implicados', '')} — {r.get('Motivo', '')} ({r.get('Grado', '')})": i
                    for i, r in df.reset_index(drop=True).iterrows()
                }
                sel_del = st.multiselect("Selecciona alertas a eliminar:", list(mapa_act.keys()), key="ms_del_act")
                if st.button("🗑️ Eliminar seleccionadas", key="btn_del_act"):
                    if sel_del:
                        borrar_activas([mapa_act[x] for x in sel_del])
                        st.rerun()

            g1, g2, g3, g4 = st.columns([1.8, 1.2, 1.4, 1.5])
            with g1:
                nom_t = st.text_input("Nombre de la tanda:", placeholder="Ej. Mostrador mañana...", label_visibility="collapsed", key="nom_t_inp")
            with g2:
                if st.button("💾 Guardar tanda", use_container_width=True):
                    guardar_tanda(df, nom_t)
                    st.toast("Tanda guardada.")
            with g3:
                if st.button("🖨️ Imprimir / PDF", use_container_width=True, key="btn_vista_pdf"):
                    st.session_state.mostrar_vista_pdf = not st.session_state.mostrar_vista_pdf
            with g4:
                st.download_button(
                    label="📥 Descargar CSV",
                    data=df.to_csv(index=False, sep=";").encode("utf-8-sig"),
                    file_name="alertas_nodofarma.csv",
                    mime="text/csv",
                    use_container_width=True,
                )

            if st.session_state.mostrar_vista_pdf and not df_f.empty:
                st.markdown("---")
                col_pdf_hdr, col_pdf_close = st.columns([4.5, 1.2])
                with col_pdf_hdr:
                    st.subheader("🖨️ Vista lista para imprimir en PDF (con colores)")
                with col_pdf_close:
                    if st.button("Cerrar vista PDF", use_container_width=True, key="btn_cerrar_vista_pdf"):
                        st.session_state.mostrar_vista_pdf = False
                        st.rerun()
                html_doc = generar_html_imprimible(df_f, sesion.get("nombre", ""))
                st.download_button(
                    label="📄 Descargar informe HTML (abrir e imprimir en PDF)",
                    data=html_doc.encode("utf-8"),
                    file_name="informe_alertas_nodofarma.html",
                    mime="text/html",
                    key="dl_html_pdf",
                )
                components.html(html_doc, height=520, scrolling=True)


if "sesion" not in st.session_state or not isinstance(st.session_state.sesion, dict):
    st.session_state.sesion = None

if st.session_state.sesion is None:
    st.title("💊 Analizador de Alertas NODOFARMA")
    st.subheader("Iniciar sesión")
    u_inp = st.text_input("Usuario", key="login_usuario")
    p_inp = st.text_input("Contraseña", type="password", key="login_clave")
    if st.button("Entrar", type="primary", key="login_entrar"):
        datos_sesion = autenticar(u_inp, p_inp)
        if datos_sesion:
            st.session_state.sesion = datos_sesion
            st.rerun()
        else:
            st.error("Usuario o contraseña incorrectos.")
else:
    try:
        renderizar_app()
    except Exception as err:
        st.error("Se produjo un error al renderizar la aplicación tras iniciar sesión:")
        st.exception(err)
