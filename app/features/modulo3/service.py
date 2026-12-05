from app.core.database import execute, fetch_all, fetch_one
from app.features.modulo3.schemas import ClienteCreate, ClienteUpdate


def listar_clientes():
    """Devuelve todos los clientes registrados junto con su tipo y estado."""
    sql = """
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
        INNER JOIN Tipos_cliente tc ON c.id_Tipo_Cliente = tc.id_Tipo_Cliente
        INNER JOIN Estados_Cliente ec ON c.id_Estado_Cliente = ec.id_Estado_Cliente
        ORDER BY c.id_Cliente DESC
    """
    return fetch_all(sql)


def obtener_cliente_por_id(id_cliente: int):
    """Busca un cliente especifico por su id_Cliente."""
    sql = """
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
        INNER JOIN Tipos_cliente tc ON c.id_Tipo_Cliente = tc.id_Tipo_Cliente
        INNER JOIN Estados_Cliente ec ON c.id_Estado_Cliente = ec.id_Estado_Cliente
        WHERE c.id_Cliente = %s
    """
    return fetch_one(sql, (id_cliente,))


def crear_cliente(datos: ClienteCreate):
    """Inserta un nuevo cliente validado por Pydantic y devuelve el registro creado."""
    sql = """
        INSERT INTO Clientes(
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
        )
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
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
    """Actualiza un cliente existente por su id_Cliente y devuelve el registro actualizado."""
    actual = obtener_cliente_por_id(id_cliente)
    if not actual:
        return None

    cambios = datos.model_dump(exclude_unset=True)
    if not cambios:
        return actual

    id_usuario = cambios.get("id_Usuario", actual["id_Usuario"])
    id_tipo_cliente = cambios.get("id_Tipo_Cliente", actual["id_Tipo_Cliente"])
    id_estado_cliente = cambios.get("id_Estado_Cliente", actual["id_Estado_Cliente"])
    rtn = cambios.get("rtn", actual["rtn"])
    primer_nombre = cambios.get("primer_Nombre", actual["primer_Nombre"])
    segundo_nombre = cambios.get("segundo_Nombre", actual["segundo_Nombre"])
    primer_apellido = cambios.get("primer_Apellido", actual["primer_Apellido"])
    segundo_apellido = cambios.get("segundo_Apellido", actual["segundo_Apellido"])
    genero = cambios.get("genero", actual["genero"])
    telefono = cambios.get("telefono", actual["telefono"])
    correo = cambios.get("correo", actual["correo"])
    es_exonerado_raw = cambios.get("es_Exonerado", actual["es_Exonerado"])
    es_exonerado = 1 if es_exonerado_raw else 0
    cod_exonerado = cambios.get("codigo_Constancia_Exonerado", actual["codigo_Constancia_Exonerado"])
    cod_sag = cambios.get("codigo_Registro_SAG", actual["codigo_Registro_SAG"])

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
        id_usuario,
        id_tipo_cliente,
        id_estado_cliente,
        rtn,
        primer_nombre,
        segundo_nombre,
        primer_apellido,
        segundo_apellido,
        genero,
        telefono,
        correo,
        es_exonerado,
        cod_exonerado,
        cod_sag,
        id_cliente,
    )
    execute(sql, params)
    return obtener_cliente_por_id(id_cliente)


def eliminar_cliente(id_cliente: int):
    """Elimina un cliente por su id_Cliente."""
    actual = obtener_cliente_por_id(id_cliente)
    if not actual:
        return False

    sql = "DELETE FROM Clientes WHERE id_Cliente = %s"
    execute(sql, (id_cliente,))
    return True