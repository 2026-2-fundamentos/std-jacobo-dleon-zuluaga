from pathlib import Path

import pandas as pd

MESES = {
    "jan": 1,
    "feb": 2,
    "mar": 3,
    "apr": 4,
    "may": 5,
    "jun": 6,
    "jul": 7,
    "aug": 8,
    "sep": 9,
    "oct": 10,
    "nov": 11,
    "dec": 12,
}


def clean_campaign_data() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Los datos de una campaña de mercadeo bancario llegaron repartidos en diez
    archivos comprimidos, `data/bank-marketing-campaing-*.csv.gz`, con
    información mezclada del cliente, de la campaña y del contexto económico.
    Su tarea es leerlos directamente desde los archivos comprimidos, sin
    descomprimirlos a mano, y separarlos en tres tablas limpias.

    Guarde cada tabla como un CSV sin comprimir en `submission/`, sin el índice
    de Pandas y con las columnas en el orden indicado:

    1. `client.csv`: `client_id`, `age`, `job`, `marital`, `education`,
       `credit_default` y `mortgage`.
       - En `job`, elimine los puntos y cambie los guiones por guiones bajos.
       - En `education`, cambie los puntos por guiones bajos y deje el valor
         `unknown` como faltante.
       - En `credit_default` y `mortgage`, escriba 1 si el valor es `yes` y 0
         en cualquier otro caso.

    2. `campaign.csv`: `client_id`, `number_contacts`, `contact_duration`,
       `previous_campaign_contacts`, `previous_outcome`, `campaign_outcome` y
       `last_contact_date`.
       - En `previous_outcome`, escriba 1 si el valor es `success` y 0 en
         cualquier otro caso.
       - En `campaign_outcome`, escriba 1 si el valor es `yes` y 0 en
         cualquier otro caso.
       - Construya `last_contact_date` a partir de las columnas `month` y
         `day`, usando el año 2022 y el formato `AAAA-MM-DD`.

    3. `economics.csv`: `client_id`, `cons_price_idx` y
       `euribor_three_months`.

    La función también debe retornar las tres tablas, en el orden `client`,
    `campaign` y `economics`.

    Ejemplo del formato de `campaign.csv`:

        client_id,number_contacts,contact_duration,...,last_contact_date
        0,1,261,...,2022-05-13
        ...
    """

    # rutas relativas a la carpeta del lab
    base = Path(__file__).resolve().parents[1]
    carpeta_salida = base / "submission"
    carpeta_salida.mkdir(parents=True, exist_ok=True)

    # leo los 10 archivos comprimidos y los uno en una sola tabla
    archivos = sorted((base / "data").glob("bank-marketing-campaing-*.csv.gz"))
    df = pd.concat((pd.read_csv(a) for a in archivos), ignore_index=True)

    # limpieza de texto
    df["job"] = df["job"].str.replace(".", "", regex=False).str.replace("-", "_")
    df["education"] = df["education"].str.replace(".", "_", regex=False)
    df["education"] = df["education"].mask(df["education"] == "unknown")

    # columnas si/no a 0 y 1
    for col in ["credit_default", "mortgage"]:
        df[col] = (df[col] == "yes").astype(int)
    df["previous_outcome"] = (df["previous_outcome"] == "success").astype(int)
    df["campaign_outcome"] = (df["campaign_outcome"] == "yes").astype(int)

    # fecha en formato AAAA-MM-DD con año fijo 2022
    mes = df["month"].str.lower().map(MESES).astype(str).str.zfill(2)
    dia = df["day"].astype(str).str.zfill(2)
    df["last_contact_date"] = "2022-" + mes + "-" + dia

    # separo en las tres tablas y ordeno por client_id
    columnas = {
        "client": [
            "client_id",
            "age",
            "job",
            "marital",
            "education",
            "credit_default",
            "mortgage",
        ],
        "campaign": [
            "client_id",
            "number_contacts",
            "contact_duration",
            "previous_campaign_contacts",
            "previous_outcome",
            "campaign_outcome",
            "last_contact_date",
        ],
        "economics": ["client_id", "cons_price_idx", "euribor_three_months"],
    }
    tablas = {}
    for nombre, cols in columnas.items():
        tabla = df[cols].sort_values("client_id").reset_index(drop=True)
        tabla.to_csv(carpeta_salida / f"{nombre}.csv", index=False)
        tablas[nombre] = tabla

    return tablas["client"], tablas["campaign"], tablas["economics"]
