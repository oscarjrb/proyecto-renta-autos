use aethelit_db;

CREATE OR REPLACE VIEW vw_vehiculos_catalogo AS
SELECT
    v.id_Vehiculo AS id_vehiculo,
    ma.nombre_Marca AS marca,
    mo.nombre_Modelo AS modelo,
    ve.anio AS anio,
    cv.nombre_Categoria_Vehiculo AS categoria,
    v.placa AS placa,
    tt.nombre_Transmision AS transmision,
    ve.capacidad_Pasajeros AS pasajeros,
    tc.nombre_Combustible AS combustible,
    ev.nombre_Estado AS disponibilidad,
    ve.tarifa_Diaria AS tarifa_diaria,
    v.vin AS vin,
    v.color AS color

FROM Vehiculos v

INNER JOIN Versiones ve
    ON v.id_Version = ve.id_Version

INNER JOIN Modelos mo
    ON ve.id_Modelo = mo.id_Modelo

INNER JOIN Marcas ma
    ON mo.id_Marca = ma.id_Marca

INNER JOIN Categorias_Vehiculo cv
    ON ve.id_Categoria_Vehiculo = cv.id_Categoria_Vehiculo

INNER JOIN Tipos_Transmision tt
    ON ve.id_Transmision = tt.id_Transmision

INNER JOIN Tipos_Combustible tc
    ON ve.id_Combustible = tc.id_Combustible

INNER JOIN Estados_Vehiculo ev
    ON v.id_Estado = ev.id_Estado;

SELECT * FROM vw_vehiculos_catalogo;

