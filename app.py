def extraer_resumen(tipo: str, motivo: str, cuerpo: str) -> str:
    cuerpo_limpio = limpiar_ruido(cuerpo)
    m_low = sin_tildes(motivo or "")

    # Separar por puntos o guiones de listado (habitual en contraindicaciones y precauciones)
    secciones = [
        re.sub(r"\[([^\]]+)\]", r"\1", s.strip(" .:-•"))
        for s in re.split(r"(?:\s+-\s+|\s*•\s*)", " " + cuerpo_limpio)
        if len(s.strip(" .:-•")) > 12
    ]
    oraciones = [
        re.sub(r"\[([^\]]+)\]", r"\1", o.strip(" .:-•"))
        for o in re.split(r"(?<=[.!?])\s+", cuerpo_limpio)
        if len(o.strip(" .:-•")) > 12
    ]

    # En contraindicaciones/precauciones, ignorar la primera línea genérica de hipersensibilidad
    # salvo que el propio motivo de la alerta sea alergia o hipersensibilidad
    es_motivo_alergia = any(k in m_low for k in ["hipersensib", "alerg"])
    if tipo in ["Contraindicación", "Precaución"] and not es_motivo_alergia:
        secciones = [
            s for s in secciones
            if not sin_tildes(s).startswith(("hipersensibilidad", "alergia a"))
        ]
        oraciones = [
            o for o in oraciones
            if not sin_tildes(o).startswith(("hipersensibilidad", "alergia a"))
        ]

    # Palabras clave del motivo + equivalencias clínicas habituales en ficha técnica
    claves = [
        re.sub(r"[^a-z]", "", sin_tildes(p))
        for p in motivo.split()
        if len(re.sub(r"[^a-z]", "", sin_tildes(p))) >= 4
    ]

    equivalencias = {
        "infarto": ["infarto", "miocardio", "isquem", "cardiovascular", "trombo", "coronar", "arterial"],
        "miocardio": ["infarto", "miocardio", "isquem", "cardiovascular", "trombo", "coronar"],
        "ictus": ["ictus", "cerebrovascular", "hemorrag", "sangr", "embol", "trombo", "intracraneal", "isquem"],
        "renal": ["renal", "aclaramiento", "creatinina", "dialisis", "rinon"],
        "hepatica": ["hepatic", "higado", "transaminas", "cirrosis", "child-pugh"],
        "embarazo": ["embaraz", "gestacion", "teratogen", "feto", "fetal"],
        "lactancia": ["lactancia", "leche materna", "amamant"],
        "ulcera": ["ulcera", "gastrointestinal", "hemorragia digestiva", "peptic"],
        "asma": ["asma", "broncoespasmo", "respirator"],
    }
    for clave_base, extras in equivalencias.items():
        if clave_base in m_low:
            claves.extend(extras)

    # 1. Buscar primero en las secciones (viñetas) y luego en oraciones la que coincida con el motivo
    for cand in secciones + oraciones:
        c_norm = sin_tildes(cand)
        if claves and any(ck in c_norm for ck in claves):
            return sintetizar_con_motivo(cand, motivo)

    # 2. Bloque IMPORTANCIA (habitual en interacciones)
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

    if secciones:
        return sintetizar_con_motivo(secciones[0], motivo)
    return f"Contraindicación relacionada con {motivo.lower()}." if tipo == "Contraindicación" else f"Alerta de {tipo.lower()} por {motivo.lower()}."
