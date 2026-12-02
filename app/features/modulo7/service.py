from datetime import date
import os
import pymysql


def get_conn():
    return pymysql.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=int(os.getenv("DB_PORT", "3306")),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", ""),
        database=os.getenv("DB_NAME", "aethelit_db"),
        cursorclass=pymysql.cursors.DictCursor,
    )


def obtener_categorias() -> list[str]:
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT nombre_Categoria_Vehiculo FROM Categorias_Vehiculo ORDER BY nombre_Categoria_Vehiculo"
            )
            return [r["nombre_Categoria_Vehiculo"] for r in cur.fetchall()]
    finally:
        conn.close()


def _obtener_penalizaciones(cur) -> float:
    """Detecta las columnas reales de Pagos y suma penalizaciones sin fallar."""
    cur.execute("SHOW COLUMNS FROM Pagos")
    columnas = [r["Field"] for r in cur.fetchall()]
    cols_lower = {c.lower(): c for c in columnas}

    col_monto = None
    for candidato in ("monto_pagado", "monto", "importe", "total", "valor"):
        if candidato in cols_lower:
            col_monto = cols_lower[candidato]
            break
    if not col_monto:
        for c in columnas:
            if "monto" in c.lower() or "pago" in c.lower():
                col_monto = c
                break
    if not col_monto:
        return 0.0

    cols_texto = [
        c
        for c in columnas
        if c != col_monto
        and any(
            k in c.lower()
            for k in (
                "ref",
                "concepto",
                "tipo",
                "desc",
                "obs",
                "nota",
                "motivo",
                "estado",
                "detalle",
            )
        )
    ]

    if not cols_texto:
        cols_texto = [c for c in columnas if c != col_monto]

    if not cols_texto:
        return 0.0

    condiciones = [
        f"UPPER(COALESCE(CAST(`{c}` AS CHAR), '')) LIKE %s" for c in cols_texto
    ]
    where_sql = " OR ".join(condiciones)
    params = []
    for _ in cols_texto:
        params.extend(["%PENAL%", "%MORA%", "%MULTA%"])

    # Armar grupos de OR por cada columna y palabra clave
    partes_or = []
    params_ordenados = []
    for c in cols_texto:
        for palabra in ("%PENAL%", "%MORA%", "%MULTA%"):
            partes_or.append(f"UPPER(COALESCE(CAST(`{c}` AS CHAR), '')) LIKE %s")
            params_ordenados.append(palabra)

    sql = f"SELECT COALESCE(SUM(`{col_monto}`), 0) AS total_penalizaciones FROM Pagos WHERE ({' OR '.join(partes_or)})"
    cur.execute(sql, params_ordenados)
    row = cur.fetchone()
    return float(row["total_penalizaciones"] or 0.0)


def generar_reporte(fecha_inicio: date, fecha_fin: date, categoria: str | None = None) -> dict:
    conn = get_conn()
    try:
        with conn.cursor() as cur:
            filtro_cat = ""
            params_cat = []
            if categoria and categoria != "Todas":
                filtro_cat = " AND cv.nombre_Categoria_Vehiculo = %s"
                params_cat.append(categoria)

            cur.execute(
                f"""
                SELECT
                    COALESCE(SUM(DATEDIFF(LEAST(COALESCE(c.fecha_Devolucion_Real, c.fecha_Fin_Estimada), %s),
                                           GREATEST(c.fecha_Inicio, %s)) + 1), 0) AS dias_alquilados,
                    COALESCE(SUM(f.total_Pagar), 0) AS ingresos_totales
                FROM Contratos c
                JOIN Vehiculos v ON c.id_Vehiculo = v.id_Vehiculo
                JOIN Versiones ver ON v.id_Version = ver.id_Version
                JOIN Categorias_Vehiculo cv ON ver.id_Categoria_Vehiculo = cv.id_Categoria_Vehiculo
                LEFT JOIN Facturas f ON f.id_Contrato = c.id_Contrato AND f.estado_Factura = 1
                WHERE c.id_Estado_Contrato <> 4
                  AND c.fecha_Inicio <= %s
                  AND COALESCE(c.fecha_Devolucion_Real, c.fecha_Fin_Estimada) >= %s
                  {filtro_cat}
                """,
                [fecha_fin, fecha_inicio, fecha_fin, fecha_inicio, *params_cat],
            )
            kpis = cur.fetchone()

            cur.execute(
                f"""
                SELECT COUNT(*) AS total_vehiculos
                FROM Vehiculos v
                JOIN Versiones ver ON v.id_Version = ver.id_Version
                JOIN Categorias_Vehiculo cv ON ver.id_Categoria_Vehiculo = cv.id_Categoria_Vehiculo
                WHERE 1=1 {filtro_cat}
                """,
                params_cat,
            )
            total_veh = cur.fetchone()["total_vehiculos"] or 0
            dias_ventana = max((fecha_fin - fecha_inicio).days + 1, 1)
            tasa_utilizacion = (
                round((kpis["dias_alquilados"] / (total_veh * dias_ventana)) * 100, 1)
                if total_veh
                else 0.0
            )

            cur.execute(
                """
                SELECT
                    cv.nombre_Categoria_Vehiculo AS categoria,
                    COALESCE(SUM(DATEDIFF(COALESCE(c.fecha_Devolucion_Real, c.fecha_Fin_Estimada), c.fecha_Inicio) + 1), 0) AS dias,
                    COALESCE(SUM(f.total_Pagar), 0) AS ingresos
                FROM Categorias_Vehiculo cv
                LEFT JOIN Versiones ver ON ver.id_Categoria_Vehiculo = cv.id_Categoria_Vehiculo
                LEFT JOIN Vehiculos v ON v.id_Version = ver.id_Version
                LEFT JOIN Contratos c ON c.id_Vehiculo = v.id_Vehiculo AND c.id_Estado_Contrato <> 4
                LEFT JOIN Facturas f ON f.id_Contrato = c.id_Contrato AND f.estado_Factura = 1
                GROUP BY cv.id_Categoria_Vehiculo, cv.nombre_Categoria_Vehiculo
                """
            )
            por_categoria = cur.fetchall()

            cur.execute(
                """
                SELECT
                    v.id_Vehiculo,
                    CONCAT(m.nombre_Marca, ' ', mo.nombre_Modelo, ' (', v.placa, ')') AS vehiculo,
                    COALESCE(SUM(DATEDIFF(COALESCE(c.fecha_Devolucion_Real, c.fecha_Fin_Estimada), c.fecha_Inicio) + 1), 0) AS dias,
                    COALESCE(SUM(f.total_Pagar), 0) AS ingresos
                FROM Vehiculos v
                JOIN Versiones ver ON v.id_Version = ver.id_Version
                JOIN Modelos mo ON ver.id_Modelo = mo.id_Modelo
                JOIN Marcas m ON mo.id_Marca = m.id_Marca
                LEFT JOIN Contratos c ON c.id_Vehiculo = v.id_Vehiculo AND c.id_Estado_Contrato <> 4
                LEFT JOIN Facturas f ON f.id_Contrato = c.id_Contrato AND f.estado_Factura = 1
                GROUP BY v.id_Vehiculo, vehiculo
                """
            )
            por_vehiculo = [
                {
                    "vehiculo": r["vehiculo"],
                    "dias": int(r["dias"]),
                    "ocupacion": round(min((int(r["dias"]) / dias_ventana) * 100, 100.0), 1),
                    "ingresos": float(r["ingresos"]),
                }
                for r in cur.fetchall()
            ]

            cur.execute(
                """
                SELECT
                    c.id_Contrato AS contrato,
                    CONCAT(m.nombre_Marca, ' ', mo.nombre_Modelo, ' (', v.placa, ')') AS vehiculo,
                    CONCAT(cl.primer_Nombre, ' ', cl.primer_Apellido) AS cliente,
                    CONCAT(TIMESTAMPDIFF(HOUR, c.fecha_Fin_Estimada, NOW()), 'h') AS retraso
                FROM Contratos c
                JOIN Vehiculos v ON c.id_Vehiculo = v.id_Vehiculo
                JOIN Versiones ver ON v.id_Version = ver.id_Version
                JOIN Modelos mo ON ver.id_Modelo = mo.id_Modelo
                JOIN Marcas m ON mo.id_Marca = m.id_Marca
                JOIN Clientes cl ON c.id_Cliente = cl.id_Cliente
                WHERE c.fecha_Devolucion_Real IS NULL
                  AND c.id_Estado_Contrato <> 4
                  AND c.fecha_Fin_Estimada < NOW()
                """
            )
            vencidos = cur.fetchall()

            renta_base = float(kpis["ingresos_totales"])
            penalizaciones = _obtener_penalizaciones(cur)

            return {
                "fecha_inicio": fecha_inicio,
                "fecha_fin": fecha_fin,
                "categoria_seleccionada": categoria or "Todas",
                "categorias_disponibles": obtener_categorias(),
                "tasa_utilizacion": tasa_utilizacion,
                "dias_alquilados": int(kpis["dias_alquilados"]),
                "ingresos_totales": round(renta_base + penalizaciones, 2),
                "retornos_vencidos": len(vencidos),
                "desglose_ingresos": {
                    "renta_base": round(renta_base, 2),
                    "penalizaciones": round(penalizaciones, 2),
                },
                "ingresos_por_categoria": por_categoria,
                "utilizacion_por_vehiculo": por_vehiculo,
                "retornos_vencidos_detalle": vencidos,
            }
    finally:
        conn.close()