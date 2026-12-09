def obtener_clave_farmacias() -> str:
    val = st.secrets.get("CLAVE_FARMACIAS", CLAVE_FARMACIAS_DEFECTO)
    return str(val).strip() if val is not None else CLAVE_FARMACIAS_DEFECTO


def obtener_clave_admin() -> str:
    if "ADMIN_PASSWORD" in st.secrets and str(st.secrets["ADMIN_PASSWORD"]).strip():
        return str(st.secrets["ADMIN_PASSWORD"]).strip()
    if "usuarios" in st.secrets:
        for _, datos in st.secrets["usuarios"].items():
            if isinstance(datos, dict) and str(datos.get("rol", "")).strip().lower() == "admin":
                if datos.get("password") is not None and str(datos.get("password")).strip():
                    return str(datos["password"]).strip()
    if "APP_PASSWORD" in st.secrets and str(st.secrets["APP_PASSWORD"]).strip():
        return str(st.secrets["APP_PASSWORD"]).strip()
    return CLAVE_FARMACIAS_DEFECTO


def validar_credenciales(usuario_raw: str, password_ingresada: str) -> dict | None:
    usuario_limpio = str(usuario_raw or "").strip()
    clave_limpia = str(password_ingresada or "").strip()
    if not usuario_limpio or not clave_limpia:
        return None

    admin_user = str(st.secrets.get("ADMIN_USUARIO", ADMIN_USUARIO_DEFECTO)).strip()
    if admin_user and usuario_limpio.upper() == admin_user.upper():
        if clave_limpia == obtener_clave_admin():
            return {
                "username": usuario_limpio.upper(),
                "nombre": str(st.secrets.get("ADMIN_NOMBRE", "Administración")).strip(),
                "rol": "admin",
            }
        return None

    if "usuarios" in st.secrets:
        cfg = st.secrets["usuarios"].get(usuario_limpio) or st.secrets["usuarios"].get(usuario_limpio.lower())
        if isinstance(cfg, dict):
            rol_cfg = str(cfg.get("rol", "usuario")).strip().lower()
            clave_cfg = str(cfg.get("password", "") or "").strip()
            clave_valida = clave_cfg or (obtener_clave_admin() if rol_cfg == "admin" else obtener_clave_farmacias())
            if clave_valida and clave_limpia == clave_valida:
                return {
                    "username": usuario_limpio,
                    "nombre": str(cfg.get("nombre", usuario_limpio)).strip(),
                    "rol": rol_cfg,
                }
            return None

    if usuario_limpio in FARMACIAS_44001_44107:
        if clave_limpia == obtener_clave_farmacias():
            nombre_fcia = FARMACIAS_44001_44107[usuario_limpio]
            return {
                "username": usuario_limpio,
                "nombre": f"{usuario_limpio} · {nombre_fcia}",
                "rol": "usuario",
            }
        return None

    return None
