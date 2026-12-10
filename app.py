def extraer_resumen(tipo: str, motivo: str, cuerpo: str, farmacos: str = "") -> str:
    cuerpo_limpio = limpiar_ruido(cuerpo)
    m_low = sin_tildes(motivo or "")
    c_low = sin_tildes(cuerpo_limpio)
    f_low = sin_tildes(farmacos or "")
    farmaco_corto = (farmacos.split(" + ")[0].strip() if farmacos else "").strip()
    nombre_f = farmaco_corto if farmaco_corto else "este medicamento"

    if tipo == "Contraindicación":
        if any(k in m_low for k in ["infarto", "miocardio", "isquem", "coronar", "cardiopatia", "arteriopatia", "ictus", "acv", "cerebrovascular", "insuficiencia cardiaca", "tromb"]):
            if "cox-2" in c_low or "celecoxib" in f_low or "aine" in c_low or "antiinflamatorio" in c_low:
                return (
                    f"El fármaco ({nombre_f}) está contraindicado en este contexto cardiovascular por el antecedente de {motivo.lower()}, "
                    f"ya que puede favorecer eventos trombóticos o cardiovasculares graves y descompensación clínica."
                )
            return (
                f"El uso de {nombre_f} está contraindicado ante {motivo.lower()} por su impacto clínico y riesgo de complicaciones cardiovasculares o trombóticas."
            )

        if any(k in m_low for k in ["renal", "rinon", "creatinina", "aclaramiento"]):
            return (
                f"El uso de {nombre_f} está contraindicado en esta situación renal ({motivo.lower()}) por riesgo de acumulación del fármaco o empeoramiento de la función renal."
            )

        if any(k in m_low for k in ["hepatic", "higado", "cirrosis", "transaminas"]):
            return (
                f"El uso de {nombre_f} está contraindicado en este cuadro hepático ({motivo.lower()}) por alteración del metabolismo o mayor riesgo de toxicidad hepática."
            )

        if any(k in m_low for k in ["embarazo", "gestacion"]):
            return (
                f"El uso de {nombre_f} está contraindicado durante el embarazo por posible riesgo fetal o teratogenicidad."
            )

        if any(k in m_low for k in ["lactancia"]):
            return (
                f"El uso de {nombre_f} está contraindicado o desaconsejado durante la lactancia por posible paso a leche materna y efecto en el lactante."
            )

        if any(k in m_low for k in ["hipersensib", "alerg"]):
            return (
                f"Está contraindicado administrar {nombre_f} ante antecedente de alergia o hipersensibilidad al principio activo o a sus excipientes por riesgo de reacción alérgica."
            )

        if any(k in m_low for k in ["ulcera", "hemorrag", "sangr", "gastrointestinal"]):
            return (
                f"El uso de {nombre_f} está contraindicado ante {motivo.lower()} por el riesgo de sangrado o complicación gastrointestinal."
            )

        if motivo and motivo.lower() not in {"no especificado", "revisar detalle de la alerta"}:
            return (
                f"El uso de {nombre_f} está contraindicado en relación con {motivo.lower()} por motivos de seguridad clínica."
            )
        return f"El uso de {nombre_f} presenta una contraindicación clínica que conviene revisar antes de dispensar."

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
