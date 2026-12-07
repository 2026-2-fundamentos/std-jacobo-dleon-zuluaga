import re
from pathlib import Path

import pandas as pd


def pregunta_01():
    """
    El archivo `data/clusters_report.txt` es un reporte de clústeres de
    palabras clave pensado para ser leído por una persona, no por un programa:
    los encabezados ocupan varias líneas, las columnas están alineadas con
    espacios y la lista de palabras clave de un clúster continúa en las líneas
    siguientes.

    Su tarea es convertir ese reporte en un DataFrame de Pandas con una fila
    por clúster y las columnas:

    - `cluster`: número del clúster, como entero.
    - `cantidad_de_palabras_clave`: como entero.
    - `porcentaje_de_palabras_clave`: como número decimal; por ejemplo, el
      texto `15,9 %` debe quedar como `15.9`.
    - `principales_palabras_clave`: todas las palabras clave del clúster en un
      solo texto, separadas por una coma y un único espacio.

    Retorne el DataFrame.

    Ejemplo del formato de la respuesta (se omite la última columna):

           cluster  cantidad_de_palabras_clave  porcentaje_de_palabras_clave
        0        1                         105                          15.9
        1        2                         102                          15.4
        ...
    """

    # lee el reporte linea por linea y arma un diccionario por cluster
    ruta = Path(__file__).resolve().parents[1] / "data" / "clusters_report.txt"
    patron = re.compile(r"^\s*(\d+)\s+(\d+)\s+(\d+,\d+)\s*%\s*(.*)$")

    clusters = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        m = patron.match(linea)
        if m:
            # linea con numeros: empieza un cluster nuevo
            numero, cantidad, porcentaje, texto = m.groups()
            clusters.append(
                {
                    "cluster": int(numero),
                    "cantidad_de_palabras_clave": int(cantidad),
                    "porcentaje_de_palabras_clave": float(porcentaje.replace(",", ".")),
                    "principales_palabras_clave": texto,
                }
            )
        elif clusters and linea.strip():
            # linea de continuacion: se pega al cluster anterior
            clusters[-1]["principales_palabras_clave"] += " " + linea

    df = pd.DataFrame(clusters)

    # saco espacios repetidos, dejo ", " entre palabras y quito el punto final
    df["principales_palabras_clave"] = (
        df["principales_palabras_clave"]
        .str.replace(r"\s+", " ", regex=True)
        .str.replace(r"\s*,\s*", ", ", regex=True)
        .str.strip(" .,")
    )

    return df
