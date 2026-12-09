
def extraer_resumen(bloque, tipo):
    # Buscar todos los apartados de IMPORTANCIA
    apartados = re.findall(
        r"IMPORTANCIA\s*(.*?)(?=MECANISMO|REFERENCIAS|BIBLIOGRAFIA|IMPORTANCIA|$)",
        bloque,
        re.IGNORECASE | re.DOTALL
    )

    if apartados:
        # Preferir el último apartado de IMPORTANCIA,
        # que suele contener la explicación más concreta.
        resumen = apartados[-1].strip()
    else:
        resumen = ""

    # Si no se encuentra, intentar recuperar el texto final
    if not resumen:
        partes = re.split(
            r"Alerta Revisada|Crear incidencia",
            bloque,
            flags=re.IGNORECASE
        )
        resumen = partes[-1].strip() if len(partes) > 1 else bloque

    # Limpiar espacios y saltos de línea
    resumen = re.sub(r"\s+", " ", resumen).strip()

    # Evitar resúmenes excesivamente largos:
    # conservar como máximo las dos primeras frases.
    frases = re.split(r"(?<=[.!?])\s+", resumen)
    resumen = " ".join(frases[:2]).strip()

    # Límite adicional de longitud
    if len(resumen) > 400:
        resumen = resumen[:397].rsplit(" ", 1)[0] + "..."

    # En reacciones adversas, aclarar que no implica
    # que la reacción se haya producido en el paciente.
    if tipo == "Reacción adversa":
        resumen = (
            "La alerta recoge posibles reacciones adversas; "
            "no confirma que se hayan producido en el paciente. "
            + resumen
        )

    return resumen if resumen else "Revisar alerta original."
