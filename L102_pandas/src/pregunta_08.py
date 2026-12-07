from pathlib import Path

import pandas as pd


def pregunta_08():
    """
    Retorne la tabla `data/tbl0.tsv` completa con una columna adicional
    llamada `suma`, al final, cuyo valor en cada fila es `c0 + c2`.

    Ejemplo del formato de la respuesta:

            c0 c1  c2          c3  suma
        0    0  E   1  1999-02-28     1
        1    1  A   2  1999-10-28     3
        2    2  B   5  1998-05-02     7
        ...
    """

    ruta = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"
    tabla = pd.read_csv(ruta, sep="\t")

    # copio la tabla para no tocar la original y agrego la columna al final
    resultado = tabla.copy()
    resultado["suma"] = resultado["c0"] + resultado["c2"]

    return resultado
