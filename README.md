# Control de ventas diario · Retail de lujo

Sistema en Excel para que una tienda de moda de lujo sepa **cada día** quién, qué córner y qué marca van llegando a la meta, y **cómo va a cerrar el mes**. El mismo análisis se replica en **SQL**, **Python (pandas)** y **Power BI**.

![Dashboard del Excel: avance y proyección de cierre](images/excel_dashboard.png)

> **Datos sintéticos.** La tienda, las marcas (Ardenne y Vireo) y los vendedores son ficticios. La estructura y el problema son reales.

---

## La historia

Trabajo en piso de venta en una tienda departamental de lujo. El seguimiento de ventas se hacía en una hoja de Excel por mes con una meta diaria en porcentaje y una tabla de vendedores por marca. Tenía tres problemas:

- **Errores a la vista.** Los días sin venta llenaban la hoja de `#¡DIV/0!`.
- **No se veía quién vendía qué.** Cualquier vendedor puede vender cualquier submarca, pero la hoja no permitía anotar la venta de cada persona por submarca y por día.
- **Totales a mano.** El acumulado por vendedor y por córner, y la diferencia contra la meta, se calculaban por separado.

Lo rediseñé para que **solo se capture en un lugar** y todo lo demás se llene solo.

## La solución

| Antes | Después |
|---|---|
| Totales y diferencias calculados aparte | Se captura una vez (fecha × vendedor × submarca) y todo lo demás sale de ahí |
| `#¡DIV/0!` en días vacíos | Fórmulas protegidas: un día sin venta se queda en blanco |
| Sin control de que las metas cuadren | Chequeo automático: las metas por vendedor deben sumar la meta del mes |
| Sin vista de córner | Venta diaria por córner y total por córner con % de avance |
| Solo se sabía lo vendido | **Proyección de cierre** y venta necesaria por día para cada vendedor |

**Cómo se calcula la proyección:** la meta del día = meta del mes × peso del día de la semana (los fines de semana pesan más). Ritmo = venta acumulada ÷ meta acumulada al corte. Proyección = ritmo × meta del mes.

![Captura diaria y tabla de vendedores](images/excel_captura.png)

## Hallazgos de enero (datos de prueba)

![Venta diaria contra meta](images/venta_diaria.png)

- Enero cerró en **$7.70 M, 84.8 % de la meta** de $9.08 M. Solo **4 de 31 días** llegaron a su meta.
- **Vireo H** aporta 38 % de la venta, pero es el córner más lejos de su meta (80.6 %).
- Los **lunes cumplen 68 %** y los **viernes 92 %**: los pesos diarios sobreestiman el inicio de semana.
- **28.8 %** de la venta es de marcas distintas al córner del vendedor (venta cruzada).
- Con corte al **día 20**, la proyección fue de **$7.42 M** contra un cierre real de $7.70 M (**error de −3.6 %**). Desde el día 10, el error promedio es de 2.4 %.

![La proyección contra el cierre real](images/proyeccion.png)

**Qué haría la gerencia con esto:** recalibrar los pesos diarios con la venta real, dar seguimiento semanal a Vireo H, reconocer la venta cruzada en los incentivos y usar la proyección desde el día 10 como alarma temprana.

## Qué hay en este repositorio

```
Control_Ventas_2027.xlsx      Libro de 12 meses + Dashboard + datos en formato largo
data/                         CSV en formato largo (generados desde el Excel)
  ventas_detalle.csv          fecha, vendedor, córner, marca, venta
  tickets_diarios.csv         fecha, vendedor, tickets, piezas
  metas.csv                   meta mensual por vendedor
  calendario.csv              peso y meta diaria de la tienda
scripts/excel_a_largo.py      Convierte la cuadrícula del Excel en esos CSV
scripts/cargar_sqlite.py      Carga los CSV en SQLite y corre las consultas
sql/analisis_ventas.sql       6 consultas: córner, ranking, venta cruzada, día de semana, proyección, semanas
notebooks/analisis_enero.ipynb  El mismo análisis con pandas y matplotlib
powerbi/medidas.dax           Medidas DAX (cumplimiento, venta cruzada, proyección)
powerbi/GUIA.md               Paso a paso para armar el dashboard en Power BI Desktop
images/                       Capturas y gráficas
```

Los cuatro caminos dan el mismo número: con corte al día 20, la proyección de cierre es **$7,420,587** en Excel, SQL, Python y Power BI.

## Cómo usarlo

**Excel.** Abre `Control_Ventas_2027.xlsx`. En la pestaña del mes, captura las celdas blancas con texto azul: venta por submarca, tickets y piezas. La tabla de vendedores, el total por córner y el **Dashboard** se actualizan solos. En el Dashboard eliges el mes y el día de corte.

**SQL**
```bash
python scripts/cargar_sqlite.py
```

**Python**
```bash
pip install pandas matplotlib jupyter
jupyter notebook notebooks/analisis_enero.ipynb
```

**Regenerar los CSV** después de capturar más meses:
```bash
python scripts/excel_a_largo.py Control_Ventas_2027.xlsx data/
```

**Power BI.** Sigue [`powerbi/GUIA.md`](powerbi/GUIA.md).

## Técnicas usadas

**Excel:** SUMIFS horizontales con dos criterios, INDIRECT y OFFSET para el selector de mes y corte, SUMPRODUCT, COUNTIFS, validación de datos, formato condicional dinámico por córner, chequeos de cuadre, ISOWEEKNUM para semanas de viernes a jueves, columnas agrupadas y gráficas combinadas.
**SQL:** CTE, JOIN, CASE, funciones de ventana (RANK).
**Python:** pandas (merge, groupby, cumsum), matplotlib y backtest de la proyección.
**Power BI:** modelo estrella, TREATAS, parámetros what-if y medidas con variables.

---

Parte de mi [Portafolio de Análisis de Datos](https://claude.ai/artifact/Uj6yiLsuy4daqaEQpEY3Ei).
