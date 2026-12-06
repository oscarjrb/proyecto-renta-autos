import secrets
from app.core.database import execute, fetch_all, fetch_one, get_connection
from app.features.modulo3.schemas import ClienteCreate, ClienteUpdate

SELECT_CLIENTE_BASE = """
    SELECT
        c.id_Cliente,
        c.id_Usuario,
        c.id_Tipo_Cliente,
        tc.nombre_Tipo AS tipo_cliente,
        c.id_Estado_Cliente,
        ec.nombre_Estado AS estado_cliente,
        c.rtn,
        c.primer_Nombre,
        c.segundo_Nombre,
        c.primer_Apellido,
        c.segundo_Apellido,
        c.genero,
        c.telefono,
        c.correo,
        c.es_Exonerado,
        c.codigo_Constancia_Exonerado,
        c.codigo_Registro_SAG
    FROM Clientes c
    INNER JOIN Tipos_Cliente tc ON c.id_Tipo_Cliente = tc.id_Tipo_Cliente
    INNER JOIN Estados_Cliente ec ON c.id_Estado_Cliente = ec.id_Estado_Cliente
"""

# Columnas que se guardan en la tabla Clientes
CAMPOS_CLIENTE = (
    "id_Usuario", "id_Tipo_Cliente", "id_Estado_Cliente", "rtn",
    "primer_Nombre", "segundo_Nombre", "primer_Apellido", "segundo_Apellido",
    "genero", "telefono", "correo", "es_Exonerado", "codigo_Constancia_Exonerado", "codigo_Registro_SAG",
)


def listar_clientes():
    return fetch_all(f"{SELECT_CLIENTE_BASE} ORDER BY c.id_Cliente DESC")


def obtener_cliente_por_id(id_cliente: int):
    return fetch_one(f"{SELECT_CLIENTE_BASE} WHERE c.id_Cliente = %s", (id_cliente,))


def obtener_catalogos():
    # Opciones para los select del formulario
    return {
        "bancos": fetch_all("SELECT id_Banco AS id, nombre_Banco AS nombre FROM Bancos_Emisores ORDER BY nombre_Banco"),
        "marcas": fetch_all("SELECT id_Marca_Tarjeta AS id, nombre_Marca_Tarjeta AS nombre FROM Marcas_Tarjeta ORDER BY nombre_Marca_Tarjeta"),
        "tipos_tarjeta": fetch_all("SELECT id_Tipo_Tarjeta AS id, nombre_Tipo_Tarjeta AS nombre FROM Tipos_Tarjeta ORDER BY nombre_Tipo_Tarjeta"),
        "categorias_licencia": fetch_all(
            "SELECT id_Categoria_Licencia AS id, nombre_Categoria AS nombre FROM Categorias_Licencia ORDER BY id_Categoria_Licencia"
        ),
    }


def obtener_licencia(id_cliente):
    licencia = fetch_one(
        """
        SELECT id_Licencia, numero_Licencia, fecha_Vencimiento
        FROM Licencias
        WHERE id_Cliente = %s
        ORDER BY fecha_Vencimiento DESC
        LIMIT 1
        """,
        (id_cliente,),
    )
    if licencia is None:
        return None
    categorias = fetch_all(
        """
        SELECT cl.id_Categoria_Licencia AS id, cl.nombre_Categoria AS nombre
        FROM Detalles_Licencia dl
        JOIN Categorias_Licencia cl ON cl.id_Categoria_Licencia = dl.id_Categoria_Licencia
        WHERE dl.id_Licencia = %s
        """,
        (licencia["id_Licencia"],),
    )
    return {
        "numero_Licencia": licencia["numero_Licencia"],
        "fecha_Vencimiento": licencia["fecha_Vencimiento"].isoformat(),
        "categorias": categorias,
    }


def listar_tarjetas(id_cliente):
    return fetch_all(
        """
        SELECT t.id_Tarjeta, t.ultimos_Digitos, t.es_Principal,
               b.nombre_Banco, m.nombre_Marca_Tarjeta, tt.nombre_Tipo_Tarjeta
        FROM Tarjetas_Cliente t
        JOIN Bancos_Emisores b ON b.id_Banco = t.id_Banco
        JOIN Marcas_Tarjeta m ON m.id_Marca_Tarjeta = t.id_Marca_Tarjeta
        JOIN Tipos_Tarjeta tt ON tt.id_Tipo_Tarjeta = t.id_Tipo_Tarjeta
        WHERE t.id_Cliente = %s
        ORDER BY t.es_Principal DESC, t.id_Tarjeta DESC
        """,
        (id_cliente,),
    )


def obtener_detalle_cliente(id_cliente):
    cliente = obtener_cliente_por_id(id_cliente)
    if cliente is None:
        return None
    cliente["licencia"] = obtener_licencia(id_cliente)
    cliente["tarjetas"] = listar_tarjetas(id_cliente)
    return cliente


def guardar_licencia(cursor, id_cliente, licencia):
    cursor.execute(
        "SELECT id_Licencia FROM Licencias WHERE id_Cliente = %s ORDER BY fecha_Vencimiento DESC LIMIT 1",
        (id_cliente,),
    )
    actual = cursor.fetchone()
    if actual:
        id_licencia = actual["id_Licencia"]
        cursor.execute(
            "UPDATE Licencias SET numero_Licencia = %s, fecha_Vencimiento = %s WHERE id_Licencia = %s",
            (licencia.numero_Licencia, licencia.fecha_Vencimiento, id_licencia),
        )
        cursor.execute("DELETE FROM Detalles_Licencia WHERE id_Licencia = %s", (id_licencia,))
    else:
        cursor.execute(
            "INSERT INTO Licencias (id_Cliente, numero_Licencia, fecha_Vencimiento) VALUES (%s, %s, %s)",
            (id_cliente, licencia.numero_Licencia, licencia.fecha_Vencimiento),
        )
        id_licencia = cursor.lastrowid

    for id_categoria in licencia.categorias:
        cursor.execute(
            "INSERT INTO Detalles_Licencia (id_Licencia, id_Categoria_Licencia) VALUES (%s, %s)",
            (id_licencia, id_categoria),
        )


def agregar_tarjeta(cursor, id_cliente, tarjeta):
    # Si la nueva es principal, las demas dejan de serlo
    if tarjeta.es_Principal:
        cursor.execute("UPDATE Tarjetas_Cliente SET es_Principal = 0 WHERE id_Cliente = %s", (id_cliente,))

    # El token simula el codigo que daria la pasarela de pagos. El numero completo nunca se guarda
    token = f"TOK-{id_cliente}-{secrets.token_hex(8)}"
    cursor.execute(
        """
        INSERT INTO Tarjetas_Cliente (id_Cliente, id_Banco, id_Marca_Tarjeta, id_Tipo_Tarjeta, token_Pasarela, ultimos_Digitos, es_Principal)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
        """,
        (id_cliente, tarjeta.id_Banco, tarjeta.id_Marca_Tarjeta, tarjeta.id_Tipo_Tarjeta,
         token, tarjeta.numero_Tarjeta[-4:], 1 if tarjeta.es_Principal else 0),
    )


def eliminar_tarjeta(id_cliente, id_tarjeta):
    # Devuelve False si la tarjeta no es de ese cliente.
    # Los contratos y pagos que la usaban quedan con id_Tarjeta en NULL (la FK es ON DELETE SET NULL)
    if not fetch_one("SELECT 1 FROM Tarjetas_Cliente WHERE id_Tarjeta = %s AND id_Cliente = %s", (id_tarjeta, id_cliente)):
        return False
    execute("DELETE FROM Tarjetas_Cliente WHERE id_Tarjeta = %s", (id_tarjeta,))
    return True


def crear_cliente(datos: ClienteCreate):
    conn = get_connection()
    try:
        conn.begin()
        with conn.cursor() as cur:
            valores = datos.model_dump(include=set(CAMPOS_CLIENTE))
            columnas = ", ".join(CAMPOS_CLIENTE)
            marcas = ", ".join(["%s"] * len(CAMPOS_CLIENTE))
            cur.execute(
                f"INSERT INTO Clientes ({columnas}) VALUES ({marcas})",
                [valores[c] for c in CAMPOS_CLIENTE],
            )
            nuevo_id = cur.lastrowid
            if datos.licencia:
                guardar_licencia(cur, nuevo_id, datos.licencia)
            if datos.tarjeta:
                agregar_tarjeta(cur, nuevo_id, datos.tarjeta)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    return obtener_detalle_cliente(nuevo_id)


def actualizar_cliente(id_cliente: int, datos: ClienteUpdate):
    actual = obtener_cliente_por_id(id_cliente)
    if not actual:
        return None

    cambios = datos.model_dump(exclude_unset=True, include=set(CAMPOS_CLIENTE))
    final = {**actual, **cambios}

    conn = get_connection()
    try:
        conn.begin()
        with conn.cursor() as cur:
            asignaciones = ", ".join(f"{c} = %s" for c in CAMPOS_CLIENTE)
            cur.execute(
                f"UPDATE Clientes SET {asignaciones} WHERE id_Cliente = %s",
                [final[c] for c in CAMPOS_CLIENTE] + [id_cliente],
            )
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
    return obtener_detalle_cliente(id_cliente)


def eliminar_cliente(id_cliente: int):
    if not obtener_cliente_por_id(id_cliente):
        return False
    conn = get_connection()
    try:
        conn.begin()
        with conn.cursor() as cur:
            cur.execute("DELETE FROM Licencias WHERE id_Cliente = %s", (id_cliente,))
            cur.execute("DELETE FROM Tarjetas_Cliente WHERE id_Cliente = %s", (id_cliente,))
            cur.execute("DELETE FROM Clientes WHERE id_Cliente = %s", (id_cliente,))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    return True