from app.core.database import execute, fetch_all, fetch_one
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


def listar_clientes():
    return fetch_all(f"{SELECT_CLIENTE_BASE} ORDER BY c.id_Cliente DESC")


def obtener_cliente_por_id(id_cliente: int):
    return fetch_one(f"{SELECT_CLIENTE_BASE} WHERE c.id_Cliente = %s", (id_cliente,))


def crear_cliente(datos: ClienteCreate):
    sql = """
        INSERT INTO Clientes (
            id_Usuario, id_Tipo_Cliente, id_Estado_Cliente,
            rtn, primer_Nombre, segundo_Nombre, primer_Apellido, segundo_Apellido,
            genero, telefono, correo, es_Exonerado, codigo_Constancia_Exonerado, codigo_Registro_SAG
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    params = (
        datos.id_Usuario,
        datos.id_Tipo_Cliente,
        datos.id_Estado_Cliente,
        datos.rtn,
        datos.primer_Nombre,
        datos.segundo_Nombre,
        datos.primer_Apellido,
        datos.segundo_Apellido,
        datos.genero,
        datos.telefono,
        datos.correo,
        1 if datos.es_Exonerado else 0,
        datos.codigo_Constancia_Exonerado,
        datos.codigo_Registro_SAG,
    )
    nuevo_id = execute(sql, params)
    return obtener_cliente_por_id(nuevo_id)


def actualizar_cliente(id_cliente: int, datos: ClienteUpdate):
    actual = obtener_cliente_por_id(id_cliente)
    if not actual:
        return None

    cambios = datos.model_dump(exclude_unset=True)
    if not cambios:
        return actual

    estado_actual = {**actual, **cambios}
    sql = """
        UPDATE Clientes
        SET
            id_Usuario = %s,
            id_Tipo_Cliente = %s,
            id_Estado_Cliente = %s,
            rtn = %s,
            primer_Nombre = %s,
            segundo_Nombre = %s,
            primer_Apellido = %s,
            segundo_Apellido = %s,
            genero = %s,
            telefono = %s,
            correo = %s,
            es_Exonerado = %s,
            codigo_Constancia_Exonerado = %s,
            codigo_Registro_SAG = %s
        WHERE id_Cliente = %s
    """
    params = (
        estado_actual["id_Usuario"],
        estado_actual["id_Tipo_Cliente"],
        estado_actual["id_Estado_Cliente"],
        estado_actual["rtn"],
        estado_actual["primer_Nombre"],
        estado_actual["segundo_Nombre"],
        estado_actual["primer_Apellido"],
        estado_actual["segundo_Apellido"],
        estado_actual["genero"],
        estado_actual["telefono"],
        estado_actual["correo"],
        1 if estado_actual["es_Exonerado"] else 0,
        estado_actual["codigo_Constancia_Exonerado"],
        estado_actual["codigo_Registro_SAG"],
        id_cliente,
    )
    execute(sql, params)
    return obtener_cliente_por_id(id_cliente)


def eliminar_cliente(id_cliente: int):
    if not obtener_cliente_por_id(id_cliente):
        return False
    execute("DELETE FROM Clientes WHERE id_Cliente = %s", (id_cliente,))
    return True