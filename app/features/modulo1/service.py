from werkzeug.security import check_password_hash, generate_password_hash
from app.core.database import fetch_one, get_connection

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