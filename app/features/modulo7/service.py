from app.core.database import fetch_all, fetch_one

# Dias que cada contrato estuvo rentado dentro del rango del reporte
# Se recorta el contrato al rango (hasta, desde)
DIAS_EN_RANGO = """
    DATEDIFF(LEAST(COALESCE(c.fecha_Devolucion_Real, c.fecha_Fin_Estimada), %s),
             GREATEST(c.fecha_Inicio, %s)) + 1
"""

# Contratos que cuentan para el reporte: los que si se rentaron (no Borrador ni Cancelado)
CONTRATOS_EN_RANGO = """
    c.id_Estado_Contrato IN (
        SELECT id_Estado_Contrato FROM Estados_Contrato
        WHERE nombre_Estado_Contrato NOT IN ('Borrador', 'Cancelado')
    )
    AND c.fecha_Inicio <= %s
    AND COALESCE(c.fecha_Devolucion_Real, c.fecha_Fin_Estimada) >= %s
"""


def generar_reporte(desde, hasta, categoria="Todas"):
    # Filtro por categoria de vehiculo
    filtro_cat, params_cat = "", []
    if categoria and categoria != "Todas":
        filtro_cat, params_cat = " AND cv.nombre_Categoria_Vehiculo = %s", [categoria]

    # vw_ingresos_contrato trae una sola fila por contrato, asi los JOIN no duplican días ni dinero
    kpis = fetch_one(
        f"""
        SELECT COALESCE(SUM({DIAS_EN_RANGO}), 0) AS dias_alquilados,
               COALESCE(SUM(ic.ingresos), 0) AS ingresos,
               COALESCE(SUM(ic.multas), 0) AS multas
        FROM Contratos c
        JOIN Vehiculos v ON c.id_Vehiculo = v.id_Vehiculo
        JOIN Versiones ver ON v.id_Version = ver.id_Version
        JOIN Categorias_Vehiculo cv ON ver.id_Categoria_Vehiculo = cv.id_Categoria_Vehiculo
        LEFT JOIN vw_ingresos_contrato ic ON ic.id_Contrato = c.id_Contrato
        WHERE {CONTRATOS_EN_RANGO} {filtro_cat}
        """,
        [hasta, desde, hasta, desde, *params_cat],
    )

    total_vehiculos = fetch_one(
        f"""
        SELECT COUNT(*) AS total
        FROM Vehiculos v
        JOIN Versiones ver ON v.id_Version = ver.id_Version
        JOIN Categorias_Vehiculo cv ON ver.id_Categoria_Vehiculo = cv.id_Categoria_Vehiculo
        WHERE 1=1 {filtro_cat}
        """,
        params_cat,
    )["total"]

    # Tasa de utilizacion = dias rentados / (vehiculos x dias del rango)
    dias_rango = (hasta - desde).days + 1
    dias_alquilados = int(kpis["dias_alquilados"])
    tasa = round(dias_alquilados / (total_vehiculos * dias_rango) * 100, 1) if total_vehiculos else 0.0

    por_categoria = fetch_all(
        f"""
        SELECT cv.nombre_Categoria_Vehiculo AS categoria,
               COALESCE(SUM({DIAS_EN_RANGO}), 0) AS dias,
               COALESCE(SUM(ic.ingresos), 0) AS ingresos
        FROM Categorias_Vehiculo cv
        LEFT JOIN Versiones ver ON ver.id_Categoria_Vehiculo = cv.id_Categoria_Vehiculo
        LEFT JOIN Vehiculos v ON v.id_Version = ver.id_Version
        LEFT JOIN Contratos c ON c.id_Vehiculo = v.id_Vehiculo AND {CONTRATOS_EN_RANGO}
        LEFT JOIN vw_ingresos_contrato ic ON ic.id_Contrato = c.id_Contrato
        WHERE 1=1 {filtro_cat}
        GROUP BY cv.id_Categoria_Vehiculo, cv.nombre_Categoria_Vehiculo
        ORDER BY cv.nombre_Categoria_Vehiculo
        """,
        [hasta, desde, hasta, desde, *params_cat],
    )

    filas_vehiculo = fetch_all(
        f"""
        SELECT CONCAT(m.nombre_Marca, ' ', mo.nombre_Modelo, ' (', v.placa, ')') AS vehiculo,
               COALESCE(SUM({DIAS_EN_RANGO}), 0) AS dias,
               COALESCE(SUM(ic.ingresos), 0) AS ingresos
        FROM Vehiculos v
        JOIN Versiones ver ON v.id_Version = ver.id_Version
        JOIN Categorias_Vehiculo cv ON ver.id_Categoria_Vehiculo = cv.id_Categoria_Vehiculo
        JOIN Modelos mo ON ver.id_Modelo = mo.id_Modelo
        JOIN Marcas m ON mo.id_Marca = m.id_Marca
        LEFT JOIN Contratos c ON c.id_Vehiculo = v.id_Vehiculo AND {CONTRATOS_EN_RANGO}
        LEFT JOIN vw_ingresos_contrato ic ON ic.id_Contrato = c.id_Contrato
        WHERE 1=1 {filtro_cat}
        GROUP BY v.id_Vehiculo, vehiculo
        ORDER BY v.id_Vehiculo
        """,
        [hasta, desde, hasta, desde, *params_cat],
    )
    por_vehiculo = [
        {
            "vehiculo": f["vehiculo"],
            "dias": int(f["dias"]),
            "ocupacion": round(min(int(f["dias"]) / dias_rango * 100, 100.0), 1),
            "ingresos": float(f["ingresos"]),
        }
        for f in filas_vehiculo
    ]

    # Contratos en curso que la fecha de devolucion ya paso y no se ha devuelto el carro
    vencidos = fetch_all(
        """
        SELECT c.id_Contrato AS contrato,
               CONCAT(m.nombre_Marca, ' ', mo.nombre_Modelo, ' (', v.placa, ')') AS vehiculo,
               CONCAT(cl.primer_Nombre, ' ', cl.primer_Apellido) AS cliente,
               CONCAT(TIMESTAMPDIFF(HOUR, c.fecha_Fin_Estimada, NOW()), 'h') AS retraso
        FROM Contratos c
        JOIN Estados_Contrato ec ON ec.id_Estado_Contrato = c.id_Estado_Contrato
        JOIN Vehiculos v ON c.id_Vehiculo = v.id_Vehiculo
        JOIN Versiones ver ON v.id_Version = ver.id_Version
        JOIN Modelos mo ON ver.id_Modelo = mo.id_Modelo
        JOIN Marcas m ON mo.id_Marca = m.id_Marca
        JOIN Clientes cl ON c.id_Cliente = cl.id_Cliente
        WHERE ec.nombre_Estado_Contrato IN ('Activo', 'Vencido')
          AND c.fecha_Devolucion_Real IS NULL
          AND c.fecha_Fin_Estimada < NOW()
        ORDER BY c.fecha_Fin_Estimada
        """
    )

    ingresos = float(kpis["ingresos"])
    multas = float(kpis["multas"])
    return {
        "fecha_inicio": desde,
        "fecha_fin": hasta,
        "categoria_seleccionada": categoria or "Todas",
        "categorias_disponibles": [
            f["nombre_Categoria_Vehiculo"]
            for f in fetch_all("SELECT nombre_Categoria_Vehiculo FROM Categorias_Vehiculo ORDER BY nombre_Categoria_Vehiculo")
        ],
        "tasa_utilizacion": tasa,
        "dias_alquilados": dias_alquilados,
        "ingresos_totales": round(ingresos, 2),
        "retornos_vencidos": len(vencidos),
        "desglose_ingresos": {"renta_base": round(ingresos - multas, 2), "penalizaciones": round(multas, 2)},
        "ingresos_por_categoria": por_categoria,
        "utilizacion_por_vehiculo": por_vehiculo,
        "retornos_vencidos_detalle": vencidos,
    }