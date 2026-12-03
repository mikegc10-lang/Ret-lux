# Guía: armar el dashboard en Power BI Desktop

Esta carpeta trae lo necesario para reconstruir el dashboard del Excel en Power BI. El archivo `.pbix` no viene incluido: armarlo es el ejercicio (Power BI Desktop es gratis y corre en Windows).

> Las medidas de `medidas.dax` están escritas para este modelo, pero no se probaron dentro de Power BI. Si alguna marca error, corregirla también es parte del ejercicio.

## 1. Cargar los datos
1. **Obtener datos › Texto/CSV** y carga los 4 archivos de `../data/`: `ventas_detalle`, `tickets_diarios`, `metas` y `calendario`.
2. En Power Query revisa los tipos: `fecha` como **Fecha**; `venta`, `meta_mensual` y `meta_dia` como **Número decimal**; `tickets` y `piezas` como **Número entero**; `peso` como **Porcentaje**.

## 2. Crear las tablas de dimensión
En **Modelado › Nueva tabla**:

```DAX
vendedores = DISTINCT ( SELECTCOLUMNS ( metas, "vendedor", metas[vendedor], "corner", metas[corner] ) )
corners = DISTINCT ( SELECTCOLUMNS ( metas, "corner", metas[corner] ) )
```

Marca `calendario` como **tabla de fechas** (columna `fecha`).

## 3. Relaciones (vista de modelo)
| Desde (1) | Hacia (*) |
|---|---|
| `calendario[fecha]` | `ventas_detalle[fecha]` |
| `calendario[fecha]` | `tickets_diarios[fecha]` |
| `vendedores[vendedor]` | `ventas_detalle[vendedor]` |
| `vendedores[vendedor]` | `tickets_diarios[vendedor]` |
| `vendedores[vendedor]` | `metas[vendedor]` |
| `corners[corner]` | `vendedores[corner]` |

`metas` no se relaciona con `calendario`: la medida **Meta mes** le pasa el mes con `TREATAS`.

## 4. Parámetro de corte
**Modelado › Nuevo parámetro › Rango numérico**: nombre `Corte`, de 1 a 31, incremento 1, valor 20. Esto crea la medida `[Valor de Corte]` y un control deslizante.

## 5. Medidas
Copia las de `medidas.dax` (una por una, con **Nueva medida**).

## 6. Página sugerida
- **Segmentadores:** `calendario[mes]` y el control de `Corte`.
- **Tarjetas:** Venta al corte · Ritmo al corte · Proyección de cierre · Brecha proyectada · Necesario por día.
- **Columnas + línea:** eje `calendario[fecha]`, columnas `Venta`, línea `Meta día`.
- **Barras:** `vendedores[vendedor]` con `Ritmo al corte` (formato condicional: rojo < 85%, ámbar < 100%, verde ≥ 100%).
- **Matriz:** filas `corners[corner]` › `vendedores[vendedor]`; valores `Meta mes`, `Venta`, `Cumplimiento %`, `Proyección de cierre`, `Estado`.
- **Barras apiladas:** `vendedores[vendedor]` con `Venta` por `ventas_detalle[marca]` (muestra la venta cruzada).

Con corte al día 20 de enero, la tarjeta de proyección debe dar **$7,420,587**, igual que el Excel, SQL y Python. Es la prueba de que el modelo quedó bien.
