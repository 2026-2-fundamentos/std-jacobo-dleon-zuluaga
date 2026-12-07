import gzip
from pathlib import Path


def pregunta_01():
    """
    Calcule la suma de los valores de la segunda columna (`value`) del
    archivo `data/data.csv.gz` y retorne el resultado como un número entero.

    Ejemplo del formato de la respuesta:

        214
    """

    ruta = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"

    # cada linea es un registro con las columnas separadas por tab
    with gzip.open(ruta, "rt", encoding="utf-8") as archivo:
        filas = [linea.rstrip("\n").split("\t") for linea in archivo if linea.strip()]

    total = 0
    for fila in filas:
        total += int(fila[1])

    return total
