from pathlib import Path

import pandas as pd

COLUMNAS = [
    "sexo",
    "tipo_de_emprendimiento",
    "idea_negocio",
    "barrio",
    "estrato",
    "comuna_ciudadano",
    "fecha_de_beneficio",
    "monto_del_credito",
    "línea_credito",
]
COLUMNAS_TEXTO = ["sexo", "tipo_de_emprendimiento", "idea_negocio", "barrio", "línea_credito"]


def limpiar_texto(serie):
    # minusculas, guiones a espacio y un solo espacio entre palabras
    return (
        serie.astype("string")
        .str.lower()
        .str.replace(r"[_-]+", " ", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )


def unificar_fechas(serie):
    # las fechas vienen en varios formatos, pruebo uno por uno
    texto = serie.astype("string").str.strip()
    fechas = pd.to_datetime(texto, format="%d/%m/%Y", errors="coerce")
    for formato in ["%Y-%m-%d", "%Y/%m/%d"]:
        fechas = fechas.fillna(pd.to_datetime(texto, format=formato, errors="coerce"))
    return fechas.dt.strftime("%Y-%m-%d")


def pregunta_01():
    """
    El archivo `data/solicitudes_de_credito.csv.gz` contiene las solicitudes de
    un programa de crédito, pero llegó sucio: tiene una columna de índice que
    no pertenece a los datos, registros duplicados, registros incompletos y
    valores que representan lo mismo escritos de formas distintas en los
    campos de texto, las fechas, el estrato y el monto.

    Su tarea es limpiarlo y guardar el resultado en
    `submission/solicitudes_de_credito.csv`, usando punto y coma (`;`) como
    separador y sin el índice de Pandas.

    El archivo limpio debe cumplir lo siguiente:

    - Contiene solamente las nueve columnas `sexo`, `tipo_de_emprendimiento`,
      `idea_negocio`, `barrio`, `estrato`, `comuna_ciudadano`,
      `fecha_de_beneficio`, `monto_del_credito` y `línea_credito`, en ese
      orden.
    - Los campos de texto están en minúsculas y sus palabras separadas por
      espacios.
    - `estrato` y `monto_del_credito` son números enteros, sin símbolos ni
      separadores de miles.
    - Todas las fechas de `fecha_de_beneficio` usan un mismo formato, por
      ejemplo `AAAA-MM-DD`.
    - No hay registros incompletos. La única excepción es
      `comuna_ciudadano`: sus valores faltantes son parte de los datos
      originales y deben conservarse.
    - No hay registros duplicados.

    Ejemplo del formato del archivo:

        sexo;tipo_de_emprendimiento;idea_negocio;barrio;estrato;...
        femenino;comercio;almacen de ropa en;los cerros el vergel;2;...
        ...
    """

    base = Path(__file__).resolve().parents[1]
    df = pd.read_csv(base / "data" / "solicitudes_de_credito.csv.gz", sep=";")

    # quito la columna de indice y pongo los nombres por posicion
    # (el encabezado de linea_credito llega con la tilde danada)
    df = df.iloc[:, 1:]
    df.columns = COLUMNAS

    for col in COLUMNAS_TEXTO:
        df[col] = limpiar_texto(df[col])

    df["fecha_de_beneficio"] = unificar_fechas(df["fecha_de_beneficio"])

    # estrato y monto como enteros, el monto trae $ y comas
    df["estrato"] = pd.to_numeric(df["estrato"], errors="coerce").astype("Int64")
    monto = df["monto_del_credito"].astype("string").str.replace(r"[$,\s]", "", regex=True)
    df["monto_del_credito"] = pd.to_numeric(monto, errors="coerce").round().astype("Int64")

    # comuna puede quedar vacia, en las demas columnas no
    obligatorias = [c for c in COLUMNAS if c != "comuna_ciudadano"]
    df = df.dropna(subset=obligatorias).drop_duplicates()
    df["comuna_ciudadano"] = df["comuna_ciudadano"].astype("Int64")

    salida = base / "submission"
    salida.mkdir(exist_ok=True)
    df.to_csv(salida / "solicitudes_de_credito.csv", sep=";", index=False)
