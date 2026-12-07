import gzip
from collections import Counter
from pathlib import Path


def pregunta_04():
    """
    Cuente cuántos registros hay en cada mes, usando la fecha de la tercera
    columna (`date`). Represente el mes como un texto de dos dígitos y retorne
    una lista de tuplas `(mes, cantidad)` ordenada por el mes.

    Ejemplo del formato de la respuesta:

        [("01", 3), ("02", 4), ("03", 2), ...]
    """

    ruta = Path(__file__).resolve().parents[1] / "data" / "data.csv.gz"

    # cada linea es un registro con las columnas separadas por tab
    with gzip.open(ruta, "rt", encoding="utf-8") as archivo:
        filas = [linea.rstrip("\n").split("\t") for linea in archivo if linea.strip()]

    # el mes son los caracteres 5 y 6 de la fecha (aaaa-mm-dd)
    meses = Counter(fila[2][5:7] for fila in filas)

    return sorted(meses.items())
