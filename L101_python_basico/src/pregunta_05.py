import gzip
from pathlib import Path


def pregunta_05():
    """
    Para cada letra de la primera columna (`letter`), encuentre el valor
    máximo y el valor mínimo de la segunda columna (`value`). Retorne una lista
    de tuplas `(letra, máximo, mínimo)` ordenada alfabéticamente por la letra.

    Ejemplo del formato de la respuesta:

        [("A", 9, 2), ("B", 9, 1), ...]
    """

    ruta = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"

    # cada linea es un registro con las columnas separadas por tab
    with gzip.open(ruta, "rt", encoding="utf-8") as archivo:
        filas = [linea.rstrip("\n").split("\t") for linea in archivo if linea.strip()]

    valores = {}
    for fila in filas:
        valores.setdefault(fila[0], []).append(int(fila[1]))

    return [(letra, max(v), min(v)) for letra, v in sorted(valores.items())]
