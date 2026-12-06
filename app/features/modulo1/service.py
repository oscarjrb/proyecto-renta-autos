from werkzeug.security import check_password_hash, generate_password_hash
from app.core.database import fetch_one, get_connection
from app.features.modulo3.service import agregar_tarjeta, guardar_licencia, obtener_catalogos, obtener_detalle_cliente

ROLES = {
    "Administrador": "admin",
    "Gerente": "gerente",
    "Asesor": "asesor",
    "Inspector": "inspector",
    "Cliente": "cliente",
}

# Valores por defecto de un cliente que se registra solo
ID_TIPO_CLIENTE = 1   # Particular
ID_ESTADO_CLIENTE = 1  # Activo


def obtener_nombre(id_usuario):
    # Nombre para mostrar en el nav
    fila = fetch_one(
        """
        SELECT CONCAT_WS(' ', primer_Nombre, primer_Apellido) AS nombre FROM Empleados WHERE id_Usuario = %s
        UNION ALL
        SELECT CONCAT_WS(' ', primer_Nombre, primer_Apellido) FROM Clientes WHERE id_Usuario = %s
        LIMIT 1
        """,
        (id_usuario, id_usuario),
    )
    return fila["nombre"] if fila else "Usuario"


def autenticar_usuario(correo, password):
    usuario = fetch_one(
        """
        SELECT u.id_Usuario, u.contrasena_Hash, r.nombre_Rol, eu.nombre_Estado
        FROM Usuarios u
        JOIN Roles r ON r.id_Rol = u.id_Rol
        JOIN Estados_Usuario eu ON eu.id_Estado_Usuario = u.id_Estado_Usuario
        WHERE u.correo_Acceso = %s
        """,
        (correo.strip(),),
    )
    # Si no existe el correo o si la contraseña esta mal
    if not usuario or not check_password_hash(usuario["contrasena_Hash"], password):
        raise ValueError("Credenciales inválidas")
    if usuario["nombre_Estado"] != "Activo":
        raise ValueError("Tu usuario está inactivo o bloqueado. Contacta al administrador.")

    cliente = fetch_one("SELECT id_Cliente FROM Clientes WHERE id_Usuario = %s", (usuario["id_Usuario"],))
    return {
        "id_Usuario": usuario["id_Usuario"],
        "rol": ROLES.get(usuario["nombre_Rol"], "cliente"),
        "id_Cliente": cliente["id_Cliente"] if cliente else None,
        "nombre": obtener_nombre(usuario["id_Usuario"]),
    }


def registrar_cliente_y_usuario(datos):
    conn = get_connection()
    try:
        conn.begin()
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM Clientes WHERE rtn = %s OR correo = %s", (datos.rtn, datos.correo))
            if cur.fetchone():
                raise ValueError("Ya existe un cliente registrado con ese RTN o correo")
            cur.execute("SELECT 1 FROM Usuarios WHERE correo_Acceso = %s", (datos.correo,))
            if cur.fetchone():
                raise ValueError("Ya existe un usuario registrado con ese correo")

            cur.execute("SELECT id_Rol FROM Roles WHERE nombre_Rol = 'Cliente'")
            id_rol = cur.fetchone()["id_Rol"]
            cur.execute("SELECT id_Estado_Usuario FROM Estados_Usuario WHERE nombre_Estado = 'Activo'")
            id_estado = cur.fetchone()["id_Estado_Usuario"]

            cur.execute(
                "INSERT INTO Usuarios (id_Rol, correo_Acceso, contrasena_Hash, id_Estado_Usuario) VALUES (%s, %s, %s, %s)",
                (id_rol, datos.correo, generate_password_hash(datos.password), id_estado),
            )
            id_usuario = cur.lastrowid

            cur.execute(
                """
                INSERT INTO Clientes (
                    id_Usuario, id_Tipo_Cliente, id_Estado_Cliente,
                    rtn, primer_Nombre, segundo_Nombre, primer_Apellido, segundo_Apellido,
                    genero, telefono, correo, es_Exonerado
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 0)
                """,
                (
                    id_usuario, ID_TIPO_CLIENTE, ID_ESTADO_CLIENTE,
                    datos.rtn, datos.primer_Nombre, datos.segundo_Nombre,
                    datos.primer_Apellido, datos.segundo_Apellido,
                    datos.genero, datos.telefono, datos.correo,
                ),
            )
            id_cliente = cur.lastrowid
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

    return {
        "id_Usuario": id_usuario,
        "rol": "cliente",
        "id_Cliente": id_cliente,
        "nombre": f"{datos.primer_Nombre} {datos.primer_Apellido}",
    }


def obtener_perfil(id_usuario, rol):
    if rol == "cliente":
        cliente = fetch_one("SELECT id_Cliente FROM Clientes WHERE id_Usuario = %s", (id_usuario,))
        if cliente is None:
            return None
        return {"tipo": "cliente", "datos": obtener_detalle_cliente(cliente["id_Cliente"]), "catalogos": obtener_catalogos()}

    empleado = fetch_one(
        """
        SELECT e.rtn, e.primer_Nombre, e.segundo_Nombre, e.primer_Apellido, e.segundo_Apellido,
               e.genero, e.telefono, e.correo, te.nombre_Tipo_Empleado AS puesto, s.nombre_Sucursal AS sucursal
        FROM Empleados e
        JOIN Tipos_Empleado te ON te.id_Tipo_Empleado = e.id_Tipo_Empleado
        LEFT JOIN Sucursales s ON s.id_Sucursal = e.id_Sucursal
        WHERE e.id_Usuario = %s
        """,
        (id_usuario,),
    )
    if empleado is None:
        return None
    return {"tipo": "empleado", "datos": empleado}


def actualizar_perfil(id_usuario, rol, datos):
    tabla = "Clientes" if rol == "cliente" else "Empleados"
    conn = get_connection()
    try:
        conn.begin()
        with conn.cursor() as cur:
            cur.execute(
                f"""
                UPDATE {tabla}
                SET primer_Nombre = %s, segundo_Nombre = %s, primer_Apellido = %s, segundo_Apellido = %s,
                    genero = %s, telefono = %s, correo = %s
                WHERE id_Usuario = %s
                """,
                (datos.primer_Nombre, datos.segundo_Nombre, datos.primer_Apellido, datos.segundo_Apellido,
                 datos.genero, datos.telefono, datos.correo, id_usuario),
            )
            cur.execute("UPDATE Usuarios SET correo_Acceso = %s WHERE id_Usuario = %s", (datos.correo, id_usuario))

            if datos.password_nueva:
                cur.execute("SELECT contrasena_Hash FROM Usuarios WHERE id_Usuario = %s", (id_usuario,))
                hash_actual = cur.fetchone()["contrasena_Hash"]
                if not datos.password_actual or not check_password_hash(hash_actual, datos.password_actual):
                    raise ValueError("La contraseña actual no es correcta.")
                cur.execute(
                    "UPDATE Usuarios SET contrasena_Hash = %s WHERE id_Usuario = %s",
                    (generate_password_hash(datos.password_nueva), id_usuario),
                )

            if rol == "cliente" and (datos.licencia or datos.tarjeta):
                cur.execute("SELECT id_Cliente FROM Clientes WHERE id_Usuario = %s", (id_usuario,))
                id_cliente = cur.fetchone()["id_Cliente"]
                if datos.licencia:
                    guardar_licencia(cur, id_cliente, datos.licencia)
                if datos.tarjeta:
                    agregar_tarjeta(cur, id_cliente, datos.tarjeta)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    return f"{datos.primer_Nombre} {datos.primer_Apellido}"