from pathlib import Path

import pandas as pd


def leer_division(carpeta_division):
    # una fila por archivo; la carpeta padre es el sentimiento
    frases = []
    etiquetas = []
    for carpeta in sorted(p for p in carpeta_division.iterdir() if p.is_dir()):
        for archivo in sorted(carpeta.glob("*.txt")):
            frases.append(archivo.read_text(encoding="utf-8").strip())
            etiquetas.append(carpeta.name)
    return pd.DataFrame({"phrase": frases, "target": etiquetas})


def pregunta_01():
    """
    Las frases de este laboratorio no están en una tabla, sino en miles de
    archivos de texto organizados en carpetas. Dentro de `data/` hay dos
    carpetas, `train/` y `test/`, y cada una contiene las carpetas
    `negative/`, `neutral/` y `positive/`. Cada archivo `.txt` contiene una
    frase, y la carpeta donde se encuentra indica su sentimiento.

    Su tarea es construir un dataset para cada división y guardarlo en:

    - `submission/train_dataset.csv`
    - `submission/test_dataset.csv`

    Cada archivo debe tener dos columnas: `phrase`, con el texto de la frase,
    y `target`, con el nombre de la carpeta de sentimiento (`negative`,
    `neutral` o `positive`). Recorra las carpetas y los archivos en orden
    alfabético, de modo que el resultado sea siempre el mismo. No guarde el
    índice de Pandas en el CSV.

    Ejemplo del formato de cada archivo:

        phrase,target
        "The real estate company posted a net loss ...",negative
        ...
        "Cardona slowed her vehicle , turned around ...",neutral
        ...
    """

    base = Path(__file__).resolve().parents[1]
    salida = base / "submission"
    salida.mkdir(exist_ok=True)

    # train y test se procesan igual, cada uno a su csv
    for division in ["train", "test"]:
        df = leer_division(base / "data" / division)
        df.to_csv(salida / f"{division}_dataset.csv", index=False)
