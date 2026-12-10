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
        clase = (
            "fila-importante"
            if ("importante" in g and "sin" not in g)
            else ("fila-sin-importancia" if "sin importancia" in g else "fila-media")
        )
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
