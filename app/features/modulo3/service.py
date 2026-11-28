from app.core.database import execute, fetch_all, fetch_one
from app.features.modulo3.schemas import ClienteCreate

def listar_clientes():
    """ Devuelve todos los clientes registrados junto con su tipo y estado."""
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
    """ Busca un cliente especifico  por su id_Cliente."""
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


