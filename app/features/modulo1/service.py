import pymysql
from werkzeug.security import check_password_hash, generate_password_hash
from app.core.database import get_connection
from app.core.permisos import obtener_config_rol


DEFAULT_TIPO_CLIENTE_ID = 5
DEFAULT_ESTADO_CLIENTE_ID = 1


def _abrir_cursor(conn):
    try:
        return conn.cursor(pymysql.cursors.DictCursor)
    except TypeError:
        return conn.cursor()


def _extraer_nombre_columna(fila) -> str | None:
    if isinstance(fila, dict):
        return fila.get("Field") or fila.get("field")
    if isinstance(fila, (tuple, list)) and len(fila) > 0:
        return fila[0]
    return None


def _obtener_columnas_tabla(cursor, tabla: str) -> set[str]:
    cursor.execute(f"SHOW COLUMNS FROM {tabla}")
    cols = set()
    for row in cursor.fetchall():
        nombre = _extraer_nombre_columna(row)
        if nombre:
            cols.add(nombre)
    return cols


def _normalizar_rol(rol_raw) -> str:
    if rol_raw is None:
        return "cliente"
    val = str(rol_raw).strip().lower()
    if val in ("1", "admin", "administrador"):
        return "admin"
    if val in ("2", "gerente", "manager", "gerencia") or "gerent" in val:
        return "gerente"
    if val in ("3", "asesor", "mostrador", "agente") or "asesor" in val:
        return "asesor"
    if val in ("4", "3_insp", "inspector", "patio") or "inspect" in val:
        return "inspector"
    if "admin" in val:
        return "admin"
    return "cliente"


def _resolver_rol_usuario(cursor, usuario: dict, cols_usuarios: set[str]) -> str:
    # 1. Si hay columna de texto de rol en Usuarios, probarla primero
    for col_texto in ("rol", "tipo_rol", "nombre_Rol", "nombre_rol"):
        if col_texto in cols_usuarios and usuario.get(col_texto):
            normalizado = _normalizar_rol(usuario.get(col_texto))
            if normalizado != "cliente" or str(usuario.get(col_texto)).strip().lower() in ("5", "cliente"):
                return normalizado

    # 2. Buscar id_Rol / id_rol y consultar la tabla Roles si existe
    id_rol = None
    for col_id in ("id_Rol", "id_rol"):
        if col_id in cols_usuarios and usuario.get(col_id) is not None:
            id_rol = usuario.get(col_id)
            break

    if id_rol is not None:
        try:
            cols_roles = _obtener_columnas_tabla(cursor, "Roles")
            col_pk_rol = "id_Rol" if "id_Rol" in cols_roles else ("id_rol" if "id_rol" in cols_roles else None)
            col_nom_rol = None
            for cand in ("nombre_Rol", "nombre_rol", "rol", "nombre", "descripcion"):
                if cand in cols_roles:
                    col_nom_rol = cand
                    break

            if col_pk_rol and col_nom_rol:
                cursor.execute(
                    f"SELECT {col_nom_rol} AS nombre_rol FROM Roles WHERE {col_pk_rol} = %s LIMIT 1",
                    (id_rol,),
                )
                fila_rol = cursor.fetchone()
                if fila_rol:
                    nombre_rol = fila_rol.get("nombre_rol") if isinstance(fila_rol, dict) else fila_rol[0]
                    if nombre_rol:
                        return _normalizar_rol(nombre_rol)
        except Exception:
            pass

        return _normalizar_rol(id_rol)

    return "cliente"


def autenticar_usuario(identificador: str, password: str) -> dict:
    conn = get_connection()
    cursor = _abrir_cursor(conn)
    try:
        cols_usuarios = _obtener_columnas_tabla(cursor, "Usuarios")

        campo_login = None
        for candidato in (
            "correo_Acceso",
            "correo_acceso",
            "correo",
            "email",
            "usuario",
            "username",
            "nombre_usuario",
        ):
            if candidato in cols_usuarios:
                campo_login = candidato
                break

        campo_pass = None
        for candidato in (
            "contrasena_Hash",
            "contrasena_hash",
            "password_hash",
            "contrasena",
            "password",
            "clave",
        ):
            if candidato in cols_usuarios:
                campo_pass = candidato
                break

        if not campo_login or not campo_pass:
            raise ValueError(
                "No se encontraron columnas de usuario o contraseña en la tabla Usuarios"
            )

        sql = f"SELECT * FROM Usuarios WHERE LOWER({campo_login}) = LOWER(%s) LIMIT 1"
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
        rol_etiqueta = _resolver_rol_usuario(cursor, usuario, cols_usuarios)
        config_rol = obtener_config_rol(rol_etiqueta)

        cursor.execute(
            "SELECT id_Cliente, rtn, primer_Nombre, primer_Apellido FROM Clientes WHERE id_Usuario = %s LIMIT 1",
            (id_usuario,),
        )
        cliente = cursor.fetchone()

        correo_usuario = (
            usuario.get("correo_Acceso")
            or usuario.get("correo_acceso")
            or usuario.get("correo")
            or usuario.get("email")
            or identificador.strip()
        )

        return {
            "id_Usuario": id_usuario,
            "correo": correo_usuario,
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
    cursor = _abrir_cursor(conn)
    try:
        conn.begin()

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
            for campo_u in (
                "correo_Acceso",
                "correo_acceso",
                "correo",
                "email",
                "usuario",
                "username",
                "nombre_usuario",
            ):
                if campo_u in cols_usuarios:
                    cursor.execute(
                        f"SELECT 1 FROM Usuarios WHERE LOWER({campo_u}) = LOWER(%s) LIMIT 1",
                        (correo_limpio,),
                    )
                    if cursor.fetchone():
                        raise ValueError(
                            "Ya existe un usuario registrado con ese correo o identificador"
                        )

            campos_insert = []
            valores_insert = []
            password_hasheada = generate_password_hash(datos.password)

            for col_u, val_u in [
                ("correo_Acceso", correo_limpio),
                ("correo_acceso", correo_limpio),
                ("correo", correo_limpio),
                ("email", correo_limpio),
                ("usuario", correo_limpio),
                ("username", correo_limpio),
                ("contrasena_Hash", password_hasheada),
                ("contrasena_hash", password_hasheada),
                ("password_hash", password_hasheada),
                ("contrasena", password_hasheada),
                ("password", password_hasheada),
                ("id_Rol", 5),
                ("id_rol", 5),
                ("rol", "cliente"),
                ("tipo_rol", "cliente"),
                ("id_Estado_Usuario", 1),
                ("id_estado_usuario", 1),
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