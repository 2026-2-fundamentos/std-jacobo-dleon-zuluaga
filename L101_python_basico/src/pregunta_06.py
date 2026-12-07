import gzip
from pathlib import Path


def pregunta_06():
    """
    La quinta columna (`metrics`) contiene pares `clave:valor` separados por
    comas. Para cada clave, encuentre el valor mínimo y el valor máximo que
    aparecen en todo el archivo. Retorne una lista de tuplas
    `(clave, mínimo, máximo)` ordenada alfabéticamente por la clave.

    Observe que el orden es mínimo y luego máximo, al contrario de la
    pregunta 5.

    Ejemplo del formato de la respuesta:

        [("aaa", 1, 9), ("bbb", 1, 9), ...]
    """

    ruta = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"

    # cada linea es un registro con las columnas separadas por tab
    with gzip.open(ruta, "rt", encoding="utf-8") as archivo:
        filas = [linea.rstrip("\n").split("\t") for linea in archivo if linea.strip()]

    por_clave = {}
    for fila in filas:
        # metrics viene como "aaa:1,bbb:2,..."
        for par in fila[4].split(","):
            clave, valor = par.split(":")
            por_clave.setdefault(clave, []).append(int(valor))

    return [(clave, min(v), max(v)) for clave, v in sorted(por_clave.items())]
