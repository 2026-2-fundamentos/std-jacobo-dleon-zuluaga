import gzip
from pathlib import Path


def pregunta_08():
    """
    Repita la pregunta 7, pero ahora cada lista de letras debe contener cada
    letra una sola vez y estar ordenada alfabéticamente. Retorne una lista de
    tuplas `(valor, letras)` ordenada por el valor.

    Ejemplo del formato de la respuesta:

        [(0, ["C"]), (1, ["B", "E"]), (2, ["A", "E"]), ...]
    """

    ruta = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"

    # cada linea es un registro con las columnas separadas por tab
    with gzip.open(ruta, "rt", encoding="utf-8") as archivo:
        filas = [linea.rstrip("\n").split("\t") for linea in archivo if linea.strip()]

    letras_por_valor = {}
    for fila in filas:
        letras_por_valor.setdefault(int(fila[1]), set()).add(fila[0])

    # el set quita repetidas y sorted las deja en orden
    return [(valor, sorted(letras)) for valor, letras in sorted(letras_por_valor.items())]
