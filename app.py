
def detectar_medicamentos(texto):

    texto_limpio = limpiar_texto(texto)

    # Solo buscar medicamentos en la cabecera de ESTA alerta
    # y en el apartado de principios activos.
    coincidencia_crear = re.search(
        r"Crear\s+incidencia",
        texto_limpio,
        flags=re.IGNORECASE
    )

    cabecera = (
        texto_limpio[:coincidencia_crear.start()]
        if coincidencia_crear
        else texto_limpio
    )

    coincidencia_revision = re.search(
        r"Alerta\s+Revisada",
        texto_limpio,
        flags=re.IGNORECASE
    )

    principios = ""

    if coincidencia_revision:
        principios = texto_limpio[coincidencia_revision.end():]

        principios = re.split(
            r"\b(?:EFECTO|IMPORTANCIA)\b",
            principios,
            maxsplit=1,
            flags=re.IGNORECASE
        )[0]

    zona_busqueda = cabecera + " " + principios

    encontrados = []

    for principio, alias_lista in MEDICAMENTOS.items():

        coincidencias = [
            alias for alias in alias_lista
            if buscar_alias(zona_busqueda, alias)
        ]

        if not coincidencias:
            continue

        alias = max(coincidencias, key=len)
        nombre = nombre_visible(principio, alias)

        encontrados.append(nombre)

    return list(dict.fromkeys(encontrados))
