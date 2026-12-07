import json
from pathlib import Path

import pandas as pd

K = 5


def pregunta_01():
    """
    Una aseguradora quiere publicar datos de sus afiliados para que un grupo
    de investigación estudie el costo de los seguros, sin que nadie pueda
    reconocer a una persona. El archivo `data/insurance.csv.gz` tiene una fila
    por afiliado con su edad (`age`), sexo (`sex`), índice de masa corporal
    (`bmi`), número de hijos (`children`), si fuma (`smoker`), región
    (`region`) y el costo de su seguro (`charges`).

    El archivo no tiene nombres ni documentos, pero eso no basta: la edad, el
    sexo, el índice de masa corporal, el número de hijos y la región son
    cuasi-identificadores, porque combinados pueden señalar a una persona.
    `smoker` es el atributo sensible que se quiere proteger.

    En este laboratorio usted va a medir el riesgo de reidentificación y a
    decidir qué publicar. Use estas definiciones:

    - Una clase de equivalencia es un grupo de registros con los mismos
      valores en todos los cuasi-identificadores. Un conjunto de datos cumple
      k-anonimato si toda clase tiene al menos k registros. Use k = 5.
    - `age_group`: `18-29`, `30-39`, `40-49` o `50-64`.
    - `bmi_group`: `bajo peso` (menos de 18.5), `normal` (desde 18.5 y menos
      de 25), `sobrepeso` (desde 25 y menos de 30) u `obesidad` (30 o más).
    - `children_group`: `0`, `1-2` o `3+`.

    Evalúe dos esquemas de generalización:

    - `with_children`: `age_group`, `sex`, `bmi_group`, `children_group` y
      `region`.
    - `without_children`: `age_group`, `sex`, `bmi_group` y `region`; el
      número de hijos no se publica.

    En cada esquema, suprima (no publique) los registros de las clases con
    menos de 5 registros. Luego, entre las clases publicadas, identifique las
    que no tienen diversidad en el atributo sensible, es decir, aquellas en
    las que todos los afiliados fuman o ninguno fuma: en esas clases, saber
    que alguien pertenece a ellas revela si fuma.

    Escriba `submission/privacy_report.json` con estas claves:

    - `original_k`: el menor tamaño de clase usando los cuasi-identificadores
      originales, sin generalizar.
    - `original_unique_records`: cuántos registros son los únicos de su clase
      con los cuasi-identificadores originales.
    - `schemes`: un diccionario con una entrada por esquema (`with_children` y
      `without_children`), cada una con las claves `quasi_identifiers` (la
      lista de columnas del esquema), `equivalence_classes` (clases antes de
      suprimir), `k_before_suppression`, `suppressed_records`,
      `published_records`, `published_classes`,
      `classes_without_smoker_diversity` y
      `records_without_smoker_diversity`.
    - `selected_scheme`: el esquema que suprime menos registros.
    - `mean_charges_original` y `mean_charges_published`: el costo promedio
      de todos los afiliados y el de los registros publicados con el esquema
      seleccionado.
    - `smoker_rate_original` y `smoker_rate_published`: la proporción de
      fumadores en ambos casos.

    Escriba también `submission/insurance_published.csv`, sin el índice de
    Pandas, con los registros publicados del esquema seleccionado, en el
    mismo orden del archivo original, y las columnas del esquema seguidas de
    `smoker` y `charges`.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "original_k": 1,
          "original_unique_records": 1330,
          "schemes": {
            "with_children": {
              "quasi_identifiers": ["age_group", "sex", ...],
              "equivalence_classes": 278,
              ...
            },
            ...
          },
          ...
        }
    """

    base = Path(__file__).resolve().parents[1]
    carpeta_salida = base / "submission"
    carpeta_salida.mkdir(parents=True, exist_ok=True)

    datos = pd.read_csv(base / "data" / "insurance.csv.gz")

    # generalizacion de edad, bmi y numero de hijos
    datos["age_group"] = pd.cut(
        datos["age"],
        bins=[0, 29, 39, 49, 200],
        labels=["18-29", "30-39", "40-49", "50-64"],
    ).astype(str)
    datos["bmi_group"] = pd.cut(
        datos["bmi"],
        bins=[0, 18.5, 25, 30, 1000],
        labels=["bajo peso", "normal", "sobrepeso", "obesidad"],
        right=False,
    ).astype(str)
    datos["children_group"] = datos["children"].map(
        lambda n: "0" if n == 0 else ("1-2" if n <= 2 else "3+")
    )

    # riesgo con los cuasi-identificadores originales
    tam_original = datos.groupby(
        ["age", "sex", "bmi", "children", "region"]
    ).size()
    k_original = int(tam_original.min())
    unicos_original = int((tam_original == 1).sum())

    def evaluar(quasi):
        # tamano de la clase a la que pertenece cada fila
        tam_fila = datos.groupby(quasi)["smoker"].transform("size")
        publicados = datos[tam_fila >= K]

        # clases sin diversidad: todos fuman o ninguno fuma
        por_clase = publicados.groupby(quasi)["smoker"].agg(
            ["nunique", "size"]
        )
        sin_diversidad = por_clase[por_clase["nunique"] == 1]

        resumen = {
            "quasi_identifiers": quasi,
            "equivalence_classes": int(datos.groupby(quasi).ngroups),
            "k_before_suppression": int(tam_fila.min()),
            "suppressed_records": int((tam_fila < K).sum()),
            "published_records": int(len(publicados)),
            "published_classes": int(len(por_clase)),
            "classes_without_smoker_diversity": int(len(sin_diversidad)),
            "records_without_smoker_diversity": int(sin_diversidad["size"].sum()),
        }
        return resumen, publicados

    esquemas = {
        "with_children": ["age_group", "sex", "bmi_group", "children_group", "region"],
        "without_children": ["age_group", "sex", "bmi_group", "region"],
    }
    resultados = {nombre: evaluar(cols) for nombre, cols in esquemas.items()}

    # me quedo con el esquema que suprime menos registros
    elegido = min(
        resultados, key=lambda n: resultados[n][0]["suppressed_records"]
    )
    publicados = resultados[elegido][1]

    reporte = {
        "original_k": k_original,
        "original_unique_records": unicos_original,
        "schemes": {nombre: res[0] for nombre, res in resultados.items()},
        "selected_scheme": elegido,
        "mean_charges_original": float(datos["charges"].mean()),
        "mean_charges_published": float(publicados["charges"].mean()),
        "smoker_rate_original": float((datos["smoker"] == "yes").mean()),
        "smoker_rate_published": float((publicados["smoker"] == "yes").mean()),
    }

    # archivos de salida
    columnas_salida = esquemas[elegido] + ["smoker", "charges"]
    publicados[columnas_salida].to_csv(
        carpeta_salida / "insurance_published.csv", index=False
    )
    (carpeta_salida / "privacy_report.json").write_text(
        json.dumps(reporte, ensure_ascii=False, indent=4), encoding="utf-8"
    )

    return reporte
