import json
import re
from pathlib import Path

import pandas as pd

COLUMNAS_REQUERIDAS = [
    "supplier_id",
    "supplier",
    "country",
    "city",
    "purchase_date",
    "amount",
    "discount",
    "weight",
    "units",
    "unit_price",
    "contact_email",
]


def normalizar_columna(nombre):
    # minusculas, sin bom ni espacios en los bordes, espacios internos a _
    nombre = str(nombre).lower().replace("\ufeff", "").strip()
    return re.sub(r"\s+", "_", nombre)


def main():
    """
    Antes de limpiar o analizar un conjunto de datos, un analista debe
    documentar qué problemas tiene. En este laboratorio usted no va a limpiar
    `data/ventas.csv.gz`: va a construir un reporte de calidad que deje evidencia
    de sus problemas, tal como están en el archivo.

    Lea `data/ventas.csv.gz` sin modificar sus valores. Para trabajar con los
    encabezados, normalícelos: páselos a minúsculas, elimine los espacios al
    inicio y al final (y cualquier marca BOM) y reemplace los espacios
    internos por `_`. Las columnas requeridas son `supplier_id`, `supplier`,
    `country`, `city`, `purchase_date`, `amount`, `discount`, `weight`,
    `units`, `unit_price` y `contact_email`.

    Escriba el reporte en `submission/data_quality_report.json` con estas
    claves:

    - `row_count`: cantidad de filas de datos.
    - `column_count`: cantidad de columnas.
    - `missing_required_columns`: lista ordenada de columnas requeridas que no
      están en el archivo.
    - `unexpected_columns`: lista ordenada de columnas del archivo que no son
      requeridas.
    - `duplicate_row_count`: cantidad de filas idénticas a una fila anterior.
    - `duplicate_supplier_id_row_count`: cantidad de filas cuyo `supplier_id`
      aparece más de una vez (cuente todas esas filas, no solo las
      repetidas).
    - `missing_value_count_by_column`: diccionario con la cantidad de valores
      faltantes de cada columna. Considere faltantes las celdas vacías y las
      que contienen `N/A`.
    - `invalid_email_count`: cantidad de valores de `contact_email` que no
      tienen la forma `usuario@dominio.extension`.
    - `invalid_unit_count`: cantidad de valores numéricos de `units` que no son
      enteros positivos. Los valores faltantes no se cuentan aquí.
    - `country_values`: lista ordenada de los valores distintos de `country`,
      escritos exactamente como aparecen en el archivo.

    La función también debe retornar el reporte como un diccionario.

    Ejemplo del formato del reporte:

        {
          "row_count": 103,
          "column_count": 11,
          "missing_required_columns": [],
          ...
          "country_values": [" Colombia ", "CO", ...]
        }
    """

    base = Path(__file__).resolve().parents[1]
    ruta_datos = base / "data" / "ventas.csv.gz"
    ruta_reporte = base / "submission" / "data_quality_report.json"

    # leo todo como texto para no tocar los valores (ej. "0001")
    df = pd.read_csv(ruta_datos, dtype=str, keep_default_na=False, encoding="utf-8-sig")
    df.columns = [normalizar_columna(c) for c in df.columns]

    # columnas que faltan y columnas que sobran
    faltantes = sorted(c for c in COLUMNAS_REQUERIDAS if c not in df.columns)
    inesperadas = sorted(c for c in df.columns if c not in COLUMNAS_REQUERIDAS)

    # duplicados: filas repetidas y filas con supplier_id repetido
    filas_duplicadas = int(df.duplicated().sum())
    if "supplier_id" in df.columns:
        id_repetido = df["supplier_id"].duplicated(keep=False)
        ids_duplicados = int(id_repetido.sum())
    else:
        ids_duplicados = 0

    # faltantes: celdas vacias o con N/A
    vacios_por_columna = {}
    for col in df.columns:
        texto = df[col].str.strip()
        vacios_por_columna[col] = int(texto.isin(["", "N/A"]).sum())

    # correos que no cumplen usuario@dominio.extension
    if "contact_email" in df.columns:
        patron_correo = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
        correos = df["contact_email"].str.strip()
        correos_invalidos = int((~correos.str.match(patron_correo)).sum())
    else:
        correos_invalidos = 0

    # units numericas que no son enteros positivos (los faltantes no cuentan)
    if "units" in df.columns:
        unidades = pd.to_numeric(df["units"], errors="coerce").dropna()
        unidades_invalidas = int(((unidades <= 0) | (unidades % 1 != 0)).sum())
    else:
        unidades_invalidas = 0

    # paises tal cual aparecen, sin limpiar
    if "country" in df.columns:
        paises = sorted(df["country"].unique())
    else:
        paises = []

    reporte = {
        "row_count": int(len(df)),
        "column_count": int(len(df.columns)),
        "missing_required_columns": faltantes,
        "unexpected_columns": inesperadas,
        "duplicate_row_count": filas_duplicadas,
        "duplicate_supplier_id_row_count": ids_duplicados,
        "missing_value_count_by_column": vacios_por_columna,
        "invalid_email_count": correos_invalidos,
        "invalid_unit_count": unidades_invalidas,
        "country_values": paises,
    }

    ruta_reporte.parent.mkdir(exist_ok=True)
    ruta_reporte.write_text(
        json.dumps(reporte, ensure_ascii=False, indent=4), encoding="utf-8"
    )

    return reporte
