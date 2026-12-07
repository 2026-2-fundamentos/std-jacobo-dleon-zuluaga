from pathlib import Path

import pandas as pd


def pregunta_13():
    """
    Combine las tablas `data/tbl0.tsv` y `data/tbl2.tsv` usando la columna
    `c0`, que ambas comparten. Luego, sume los valores de la columna `c5b`
    para cada categoría de la columna `c1`. Retorne una Serie de Pandas cuyo
    índice son las categorías, en orden alfabético, y cuyos valores son las
    sumas.

    Ejemplo del formato de la respuesta:

        c1
        A    146
        B    134
        C     81
        ...
    """

    ruta = Path(__file__).resolve().parents[1] / "data" / "tbl0.tsv"
    tbl0 = pd.read_csv(ruta, sep="\t")

    ruta = Path(__file__).resolve().parents[1] / "data" / "tbl2.tsv"
    tbl2 = pd.read_csv(ruta, sep="\t")

    # unir por c0 y sumar c5b por categoria
    unido = pd.merge(tbl0, tbl2, on="c0")
    sumas = unido.groupby("c1")["c5b"].sum()

    return sumas.sort_index()
