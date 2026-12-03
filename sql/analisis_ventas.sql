-- =====================================================================
-- Control de ventas · retail de lujo (datos sintéticos)
-- Motor: SQLite (funciona igual en PostgreSQL con cambios mínimos)
-- Carga los CSV de /data en tablas con el mismo nombre:
--   ventas_detalle, tickets_diarios, metas, calendario
-- (ver scripts/cargar_sqlite.py)
-- =====================================================================


-- 1) Cumplimiento por córner en enero ---------------------------------
SELECT
    m.corner,
    SUM(m.meta_mensual)                                   AS meta,
    COALESCE(v.venta, 0)                                  AS venta,
    ROUND(100.0 * COALESCE(v.venta, 0) / SUM(m.meta_mensual), 1) AS cumplimiento_pct
FROM metas m
LEFT JOIN (
    SELECT corner, SUM(venta) AS venta
    FROM ventas_detalle
    WHERE mes = 'Enero'
    GROUP BY corner
) v ON v.corner = m.corner
WHERE m.mes = 'Enero'
GROUP BY m.corner
ORDER BY cumplimiento_pct DESC;


-- 2) Ranking de vendedores: cumplimiento, ticket promedio y piezas por ticket
WITH venta AS (
    SELECT vendedor, SUM(venta) AS venta
    FROM ventas_detalle WHERE mes = 'Enero' GROUP BY vendedor
), tk AS (
    SELECT vendedor, SUM(tickets) AS tickets, SUM(piezas) AS piezas
    FROM tickets_diarios WHERE mes = 'Enero' GROUP BY vendedor
)
SELECT
    m.vendedor,
    m.corner,
    m.meta_mensual                                        AS meta,
    v.venta,
    ROUND(100.0 * v.venta / m.meta_mensual, 1)            AS cumplimiento_pct,
    ROUND(1.0 * v.venta / tk.tickets, 0)                  AS ticket_promedio,
    ROUND(1.0 * tk.piezas / tk.tickets, 2)                AS piezas_por_ticket,
    RANK() OVER (ORDER BY 1.0 * v.venta / m.meta_mensual DESC) AS lugar
FROM metas m
JOIN venta v ON v.vendedor = m.vendedor
JOIN tk    ON tk.vendedor = m.vendedor
WHERE m.mes = 'Enero'
ORDER BY lugar;


-- 3) Venta cruzada: qué parte de la venta de cada vendedor es de marcas
--    distintas a la de su córner
SELECT
    vendedor,
    corner,
    SUM(venta)                                                         AS venta_total,
    SUM(CASE WHEN marca <> corner THEN venta ELSE 0 END)               AS venta_otras_marcas,
    ROUND(100.0 * SUM(CASE WHEN marca <> corner THEN venta ELSE 0 END) / SUM(venta), 1) AS venta_cruzada_pct
FROM ventas_detalle
WHERE mes = 'Enero'
GROUP BY vendedor, corner
ORDER BY venta_cruzada_pct DESC;


-- 4) Cumplimiento por día de la semana (¿los pesos diarios están bien?)
SELECT
    c.dia,
    SUM(c.meta_dia)                                       AS meta,
    SUM(COALESCE(v.venta, 0))                             AS venta,
    ROUND(100.0 * SUM(COALESCE(v.venta, 0)) / SUM(c.meta_dia), 1) AS cumplimiento_pct
FROM calendario c
LEFT JOIN (
    SELECT fecha, SUM(venta) AS venta FROM ventas_detalle GROUP BY fecha
) v ON v.fecha = c.fecha
WHERE c.mes = 'Enero'
GROUP BY c.dia
ORDER BY cumplimiento_pct;


-- 5) Proyección de cierre con corte al día 20 ---------------------------
--    ritmo = venta acumulada ÷ meta acumulada al corte
--    proyección = ritmo × meta del mes
WITH corte AS (SELECT '2027-01-20' AS fecha),
acum AS (
    SELECT
        SUM(CASE WHEN c.fecha <= (SELECT fecha FROM corte) THEN c.meta_dia ELSE 0 END) AS meta_corte,
        SUM(c.meta_dia)                                                               AS meta_mes
    FROM calendario c WHERE c.mes = 'Enero'
),
venta AS (
    SELECT SUM(venta) AS venta_corte
    FROM ventas_detalle
    WHERE mes = 'Enero' AND fecha <= (SELECT fecha FROM corte)
)
SELECT
    venta.venta_corte,
    ROUND(acum.meta_corte, 0)                                       AS meta_corte,
    ROUND(100.0 * venta.venta_corte / acum.meta_corte, 1)           AS ritmo_pct,
    ROUND(venta.venta_corte / acum.meta_corte * acum.meta_mes, 0)   AS proyeccion_cierre,
    (SELECT SUM(venta) FROM ventas_detalle WHERE mes = 'Enero')     AS cierre_real
FROM acum, venta;


-- 6) Venta por semana retail (viernes a jueves) -------------------------
SELECT
    semana,
    MIN(fecha)              AS desde,
    MAX(fecha)              AS hasta,
    SUM(venta)              AS venta,
    COUNT(DISTINCT fecha)   AS dias_con_venta
FROM ventas_detalle
WHERE mes = 'Enero'
GROUP BY semana
ORDER BY desde;
