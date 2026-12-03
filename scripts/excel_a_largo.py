"""
Convierte la captura del Excel (fecha × vendedor × submarca) en tablas largas
listas para SQL, Power BI o pandas.

Uso:
    python scripts/excel_a_largo.py Control_Ventas_2027.xlsx data/

Genera:
    ventas_detalle.csv   una fila por fecha, vendedor y marca con venta
    tickets_diarios.csv  una fila por fecha y vendedor con tickets y piezas
    metas.csv            meta mensual de cada vendedor
    calendario.csv       peso y meta diaria de la tienda

Lee los valores guardados del libro: ábrelo y guárdalo en Excel antes de correrlo
para que las fórmulas tengan su último resultado.
"""
import csv
import datetime
import sys
from pathlib import Path

from openpyxl import load_workbook

MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio",
         "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]
DIAS = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"]

# Estructura de cada pestaña de mes
PRIMER_DIA, ULTIMO_DIA = 6, 36   # filas de los días 1 a 31
COL_CAPTURA = 14                 # columna N: primer bloque de vendedor
ANCHO_BLOQUE = 10                # 7 marcas + Total + Tickets + Piezas
N_MARCAS = 7
FILA_VENDEDORES = 41             # tabla de abajo: córner (A), nombre (B), meta (D)
N_VENDEDORES = 8


def semana_retail(fecha):
    """Semana de viernes a jueves, con el número ISO del viernes que la abre."""
    viernes = fecha - datetime.timedelta(days=(fecha.weekday() - 4) % 7)
    return "W%02d" % viernes.isocalendar()[1]


def numero(valor):
    return valor if isinstance(valor, (int, float)) else 0


def main(libro, salida):
    wb = load_workbook(libro, data_only=True)
    salida = Path(salida)
    salida.mkdir(parents=True, exist_ok=True)
    ventas, tickets, metas, calendario = [], [], [], []

    for mes in MESES:
        if mes not in wb.sheetnames:
            continue
        ws = wb[mes]
        marcas = [ws.cell(5, COL_CAPTURA + k).value for k in range(N_MARCAS)]
        vendedores = []
        for i in range(N_VENDEDORES):
            fila = FILA_VENDEDORES + i
            nombre = ws.cell(fila, 2).value or "(sin nombre)"
            corner = ws.cell(fila, 1).value
            vendedores.append((nombre, corner))
            metas.append([mes, nombre, corner, numero(ws.cell(fila, 4).value)])

        for fila in range(PRIMER_DIA, ULTIMO_DIA + 1):
            fecha = ws.cell(fila, 3).value
            if not isinstance(fecha, datetime.datetime):
                continue
            fecha = fecha.date()
            calendario.append([fecha.isoformat(), mes, semana_retail(fecha), DIAS[fecha.weekday()],
                               numero(ws.cell(fila, 4).value), round(numero(ws.cell(fila, 5).value), 2)])
            for i, (nombre, corner) in enumerate(vendedores):
                inicio = COL_CAPTURA + i * ANCHO_BLOQUE
                for k, marca in enumerate(marcas):
                    venta = numero(ws.cell(fila, inicio + k).value)
                    if venta:
                        ventas.append([fecha.isoformat(), mes, semana_retail(fecha), DIAS[fecha.weekday()],
                                       nombre, corner, marca, venta])
                tk = numero(ws.cell(fila, inicio + N_MARCAS + 1).value)
                pz = numero(ws.cell(fila, inicio + N_MARCAS + 2).value)
                if tk or pz:
                    tickets.append([fecha.isoformat(), mes, nombre, corner, tk, pz])

    tablas = {
        "ventas_detalle.csv": (["fecha", "mes", "semana", "dia", "vendedor", "corner", "marca", "venta"], ventas),
        "tickets_diarios.csv": (["fecha", "mes", "vendedor", "corner", "tickets", "piezas"], tickets),
        "metas.csv": (["mes", "vendedor", "corner", "meta_mensual"], metas),
        "calendario.csv": (["fecha", "mes", "semana", "dia", "peso", "meta_dia"], calendario),
    }
    for nombre, (encabezado, filas) in tablas.items():
        with open(salida / nombre, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(encabezado)
            w.writerows(filas)
        print(f"{nombre}: {len(filas)} filas")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
