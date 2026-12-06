USE aethelit_db;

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
    COALESCE(v.tarifa_Personalizada, ve.tarifa_Diaria) AS tarifa_diaria,
    v.imagen_Url AS imagen_url
FROM Vehiculos v
INNER JOIN Versiones ve ON v.id_Version = ve.id_Version
INNER JOIN Modelos mo ON ve.id_Modelo = mo.id_Modelo
INNER JOIN Marcas ma ON mo.id_Marca = ma.id_Marca
INNER JOIN Categorias_Vehiculo cv ON ve.id_Categoria_Vehiculo = cv.id_Categoria_Vehiculo
INNER JOIN Tipos_Transmision tt ON ve.id_Transmision = tt.id_Transmision
INNER JOIN Tipos_Combustible tc ON ve.id_Combustible = tc.id_Combustible
INNER JOIN Estados_Vehiculo ev ON v.id_Estado = ev.id_Estado;


CREATE OR REPLACE VIEW vw_ingresos_contrato AS
SELECT
    f.id_Contrato,
    SUM(f.total_Pagar) AS ingresos,
    COALESCE(SUM(df.multas), 0) AS multas
FROM Facturas f
LEFT JOIN (
    SELECT id_Factura, SUM(subtotal) AS multas
    FROM Detalles_Factura
    WHERE item LIKE 'Multas%'
    GROUP BY id_Factura
) df ON df.id_Factura = f.id_Factura
WHERE f.estado_Factura = 1
  AND f.numero_Factura NOT LIKE 'DEP-%'
GROUP BY f.id_Contrato;
