
def extraer_bloques(texto):
    """
    Separa las alertas aunque NODOFARMA pegue la imagen
    y el tipo de alerta juntos o con saltos de línea.
    """

    texto = texto.replace("\r\n", "\n").replace("\r", "\n")

    # Localiza los encabezados de las alertas.
    patron = re.compile(
        r"\[image\]\([^)]*\)\s*"
        r"(CONTRAINDICACI[ÓO]N|INTERACCI[ÓO]N|"
        r"PRECAUCI[ÓO]N|REACCI[ÓO]N\s+ADVERSA|DUPLICIDAD)",
        re.IGNORECASE
    )

    coincidencias = list(patron.finditer(texto))

    # Segundo intento: tipo de alerta sin imagen.
    if not coincidencias:
        patron = re.compile(
            r"(?im)^[ \t]*"
            r"(CONTRAINDICACI[ÓO]N|INTERACCI[ÓO]N|"
            r"PRECAUCI[ÓO]N|REACCI[ÓO]N\s+ADVERSA|DUPLICIDAD)"
            r"[ \t]*$"
        )
        coincidencias = list(patron.finditer(texto))

    if not coincidencias:
        return []

    bloques = []

    for i, coincidencia in enumerate(coincidencias):
        inicio = coincidencia.start()

        if i + 1 < len(coincidencias):
            final = coincidencias[i + 1].start()
        else:
            final = len(texto)

        bloque = texto[inicio:final].strip()

        if bloque:
            bloques.append(bloque)

    return bloques
