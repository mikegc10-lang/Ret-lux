"""
Carga los CSV de /data en una base SQLite y corre las consultas de sql/analisis_ventas.sql.

Uso:
    python scripts/cargar_sqlite.py            # crea ventas.db y muestra los resultados
"""
import csv
import sqlite3
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
TABLAS = ["ventas_detalle", "tickets_diarios", "metas", "calendario"]


def cargar(con):
    for tabla in TABLAS:
        with open(RAIZ / "data" / f"{tabla}.csv", encoding="utf-8") as f:
            filas = list(csv.reader(f))
        enc, datos = filas[0], filas[1:]
        con.execute(f"DROP TABLE IF EXISTS {tabla}")
        con.execute(f"CREATE TABLE {tabla} ({', '.join(enc)})")
        con.executemany(f"INSERT INTO {tabla} VALUES ({', '.join('?' * len(enc))})",
                        [[float(x) if x.replace('.', '', 1).isdigit() else x for x in fila] for fila in datos])
    con.commit()


def correr(con):
    texto = (RAIZ / "sql" / "analisis_ventas.sql").read_text(encoding="utf-8")
    bloques = [b.strip() for b in texto.split(";") if "SELECT" in b]
    for b in bloques:
        titulo = next((l for l in b.splitlines() if l.startswith("-- ") and l[3:4].isdigit()), "")
        cur = con.execute(b)
        print("\n" + titulo)
        print(" | ".join(d[0] for d in cur.description))
        for fila in cur.fetchall():
            print(" | ".join(str(x) for x in fila))


if __name__ == "__main__":
    con = sqlite3.connect(RAIZ / "ventas.db")
    cargar(con)
    correr(con)
