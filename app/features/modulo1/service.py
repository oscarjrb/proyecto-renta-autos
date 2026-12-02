from werkzeug.security import check_password_hash, generate_password_hash
from app.core.database import get_connection
from app.core.permisos import obtener_config_rol


DEFAULT_TIPO_CLIENTE_ID = 5
DEFAULT_ESTADO_CLIENTE_ID = 1


def _obtener_columnas_tabla(cursor, tabla: str) -> set[str]:
    cursor.execute(f"SHOW COLUMNS FROM {tabla}")
    return {row[0] for row in cursor.fetchall()}


def _normalizar_rol(rol_raw) -> str:
    val = str(rol_raw or "cliente").strip().lower()
    if val in ("1", "admin", "administrador"):
        return "admin"
    if val in ("gerente", "manager"):
        return "gerente"
    if val in ("2", "asesor", "mostrador", "agente"):
        return "asesor"
    if val in ("3", "inspector", "patio"):
        return "inspector"
    return "cliente"


def autenticar_usuario(identificador: str, password: str) -> dict:
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cols_usuarios = _obtener_columnas_tabla(cursor, "Usuarios")

        campo_login = None
        for candidato in ("correo", "email", "usuario", "username", "nombre_usuario"):
            if candidato in cols_usuarios:
                campo_login = candidato
                break

        campo_pass = None
        for candidato in ("password_hash", "contrasena_hash", "contrasena", "password", "clave"):
            if candidato in cols_usuarios:
                campo_pass = candidato
                break

        campo_rol = None
        for candidato in ("rol", "tipo_rol", "id_Rol", "id_rol"):
            if candidato in cols_usuarios:
                campo_rol = candidato
                break

        if not campo_login or not campo_pass:
            raise ValueError("No se encontraron columnas de usuario o contraseña en la tabla Usuarios")

        sql = f"SELECT * FROM Usuarios WHERE {campo_login} = %s LIMIT 1"
        cursor.execute(sql, (identificador.strip(),))
        usuario = cursor.fetchone()

        if not usuario:
            raise ValueError("Credenciales inválidas")

        stored_pass = usuario.get(campo_pass) or ""
        password_ok = False
        try:
            password_ok = check_password_hash(stored_pass, password)
        except Exception:
            password_ok = False

        if not password_ok and stored_pass == password:
            password_ok = True

        if not password_ok:
            raise ValueError("Credenciales inválidas")

        id_usuario = usuario.get("id_Usuario") or usuario.get("id_usuario")
        rol_etiqueta = _normalizar_rol(usuario.get(campo_rol) if campo_rol else "cliente")
        config_rol = obtener_config_rol(rol_etiqueta)

        cursor.execute(
            "SELECT id_Cliente, rtn, primer_Nombre, primer_Apellido FROM Clientes WHERE id_Usuario = %s LIMIT 1",
            (id_usuario,),
        )
        cliente = cursor.fetchone()

        return {
            "id_Usuario": id_usuario,
            "correo": usuario.get("correo") or usuario.get("email") or identificador.strip(),
            "rol": rol_etiqueta,
            "destino": config_rol["destino_login"],
            "menu": config_rol["menu"],
            "cliente": cliente,
        }
    finally:
        cursor.close()
        conn.close()


def registrar_cliente_y_usuario(datos) -> dict:
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        conn.start_transaction()

        correo_limpio = str(datos.correo).strip()

        cursor.execute(
            "SELECT id_Cliente FROM Clientes WHERE rtn = %s OR correo = %s LIMIT 1",
            (datos.rtn, correo_limpio),
        )
        existente = cursor.fetchone()
        if existente:
            raise ValueError("Ya existe un cliente registrado con ese RTN o correo")

        cols_usuarios = _obtener_columnas_tabla(cursor, "Usuarios")
        id_usuario_creado = None

        if cols_usuarios:
            for campo_u in ("correo", "email", "usuario", "username", "nombre_usuario"):
                if campo_u in cols_usuarios:
                    cursor.execute(
                        f"SELECT 1 FROM Usuarios WHERE {campo_u} = %s LIMIT 1",
                        (correo_limpio,),
                    )
                    if cursor.fetchone():
                        raise ValueError("Ya existe un usuario registrado con ese correo o identificador")

            campos_insert = []
            valores_insert = []
            password_hasheada = generate_password_hash(datos.password)

            for col_u, val_u in [
                ("correo", correo_limpio),
                ("email", correo_limpio),
                ("usuario", correo_limpio),
                ("username", correo_limpio),
                ("password_hash", password_hasheada),
                ("contrasena_hash", password_hasheada),
                ("contrasena", password_hasheada),
                ("password", password_hasheada),
                ("rol", "cliente"),
                ("tipo_rol", "cliente"),
            ]:
                if col_u in cols_usuarios and col_u not in campos_insert:
                    campos_insert.append(col_u)
                    valores_insert.append(val_u)

            if campos_insert:
                placeholders = ", ".join(["%s"] * len(valores_insert))
                cols_sql = ", ".join(campos_insert)
                cursor.execute(
                    f"INSERT INTO Usuarios ({cols_sql}) VALUES ({placeholders})",
                    tuple(valores_insert),
                )
                id_usuario_creado = cursor.lastrowid

        cursor.execute(
            """
            INSERT INTO Clientes (
                id_Usuario,
                id_Tipo_Cliente,
                id_Estado_Cliente,
                rtn,
                primer_Nombre,
                segundo_Nombre,
                primer_Apellido,
                segundo_Apellido,
                genero,
                telefono,
                correo,
                es_Exonerado,
                codigo_Constancia_Exonerado,
                codigo_Registro_SAG
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                id_usuario_creado,
                DEFAULT_TIPO_CLIENTE_ID,
                DEFAULT_ESTADO_CLIENTE_ID,
                datos.rtn,
                datos.primer_Nombre.strip(),
                datos.segundo_Nombre,
                datos.primer_Apellido.strip(),
                datos.segundo_Apellido,
                datos.genero,
                datos.telefono.strip(),
                correo_limpio,
                0,
                None,
                None,
            ),
        )

        id_cliente_creado = cursor.lastrowid
        conn.commit()
        config_rol = obtener_config_rol("cliente")

        return {
            "id_Cliente": id_cliente_creado,
            "id_Usuario": id_usuario_creado,
            "id_Tipo_Cliente": DEFAULT_TIPO_CLIENTE_ID,
            "rtn": datos.rtn,
            "primer_Nombre": datos.primer_Nombre.strip(),
            "primer_Apellido": datos.primer_Apellido.strip(),
            "correo": correo_limpio,
            "es_Exonerado": False,
            "rol": "cliente",
            "destino": config_rol["destino_login"],
            "menu": config_rol["menu"],
        }
    except Exception:
        conn.rollback()
        raise
    finally:
        cursor.close()
        conn.close()