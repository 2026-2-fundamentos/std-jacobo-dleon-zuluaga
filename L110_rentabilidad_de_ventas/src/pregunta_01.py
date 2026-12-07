from pathlib import Path

import pandas as pd


def pregunta_01() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Una cadena de suministros de oficina vende mucho, pero la gerencia
    sospecha que parte de esas ventas no deja utilidad. El archivo
    `data/superstore_orders.csv.gz` tiene una fila por línea de pedido, con
    el número de pedido (`Order ID`), las ventas (`Sales`), la utilidad
    (`Profit`), el descuento aplicado (`Discount`, como proporción), el
    segmento del cliente (`Customer Segment`) y la categoría del producto
    (`Product Category`). Una utilidad negativa significa que la línea se
    vendió con pérdida.

    Use estas definiciones:

    - Margen (`profit_margin`): utilidad sobre ventas.
    - Línea con pérdida: una línea cuya utilidad es negativa.
    - `loss_line_rate`: la proporción de líneas con pérdida.
    - `lost_profit`: la suma de las pérdidas de las líneas con pérdida,
      escrita como número positivo.
    - Rango de descuento (`discount_band`): `0%` si no hubo descuento,
      `1%-5%` si fue mayor que 0 y hasta 5 %, `6%-10%` si fue mayor que 5 % y
      hasta 10 %, y `más de 10%` en otro caso.

    Genere tres archivos en `submission/`, sin el índice de Pandas y con las
    columnas en el orden indicado:

    1. `profitability_summary.csv`, con una sola fila: `lines` (cantidad de
       líneas), `orders` (pedidos distintos), `sales`, `profit`,
       `profit_margin`, `loss_lines` (cantidad de líneas con pérdida),
       `loss_line_rate` y `lost_profit`.

    2. `discount_summary.csv`, con una fila por rango de descuento, en el
       orden en que se definieron arriba: `discount_band`, `lines`, `sales`,
       `profit`, `profit_margin`, `loss_line_rate` y `lost_profit`.

    3. `priority_segments.csv`, con los cinco segmentos segmento–categoría
       que más utilidad pierden: `Customer Segment`, `Product Category`,
       `lines`, `sales`, `profit`, `profit_margin` y `lost_profit`. Considere
       solamente segmentos con al menos 100 líneas y ordénelos por
       `lost_profit` de mayor a menor.

    La función también debe retornar las tres tablas, en el mismo orden.

    Ejemplo del formato de `discount_summary.csv`:

        discount_band,lines,sales,profit,profit_margin,loss_line_rate,...
        0%,166,170539.05,29472.3789,0.1728,0.488,...
        ...
    """

    base = Path(__file__).resolve().parents[1]
    carpeta_salida = base / "submission"
    carpeta_salida.mkdir(parents=True, exist_ok=True)

    # el csv usa ; como separador y coma decimal
    df = pd.read_csv(
        base / "data" / "superstore_orders.csv.gz",
        sep=";",
        decimal=",",
        encoding="utf-8-sig",
    )

    # perdida de cada linea (positiva, 0 si no hubo perdida)
    df["con_perdida"] = df["Profit"] < 0
    df["perdida"] = (-df["Profit"]).where(df["con_perdida"], 0.0)

    # 1. resumen general
    ventas = df["Sales"].sum()
    utilidad = df["Profit"].sum()
    n_lineas = len(df)
    n_perdida = df["con_perdida"].sum()
    resumen = pd.DataFrame(
        {
            "lines": [n_lineas],
            "orders": [df["Order ID"].nunique()],
            "sales": [ventas],
            "profit": [utilidad],
            "profit_margin": [utilidad / ventas],
            "loss_lines": [n_perdida],
            "loss_line_rate": [n_perdida / n_lineas],
            "lost_profit": [df["perdida"].sum()],
        }
    )

    # 2. resumen por rango de descuento
    nombres_rangos = ["0%", "1%-5%", "6%-10%", "más de 10%"]
    df["discount_band"] = pd.cut(
        df["Discount"],
        bins=[-float("inf"), 0, 0.05, 0.10, float("inf")],
        labels=nombres_rangos,
    )
    por_rango = df.groupby("discount_band", observed=False).agg(
        lines=("Profit", "size"),
        sales=("Sales", "sum"),
        profit=("Profit", "sum"),
        loss_line_rate=("con_perdida", "mean"),
        lost_profit=("perdida", "sum"),
    )
    por_rango["profit_margin"] = por_rango["profit"] / por_rango["sales"]
    descuentos = por_rango.reset_index()[
        [
            "discount_band",
            "lines",
            "sales",
            "profit",
            "profit_margin",
            "loss_line_rate",
            "lost_profit",
        ]
    ]
    descuentos["discount_band"] = descuentos["discount_band"].astype(str)

    # 3. segmento-categoria con mas utilidad perdida (minimo 100 lineas)
    segmentos = df.groupby(["Customer Segment", "Product Category"]).agg(
        lines=("Profit", "size"),
        sales=("Sales", "sum"),
        profit=("Profit", "sum"),
        lost_profit=("perdida", "sum"),
    )
    segmentos = segmentos[segmentos["lines"] >= 100].reset_index()
    segmentos["profit_margin"] = segmentos["profit"] / segmentos["sales"]
    prioritarios = (
        segmentos.sort_values("lost_profit", ascending=False)
        .head(5)
        .reset_index(drop=True)[
            [
                "Customer Segment",
                "Product Category",
                "lines",
                "sales",
                "profit",
                "profit_margin",
                "lost_profit",
            ]
        ]
    )

    # guardo los tres archivos
    resumen.to_csv(carpeta_salida / "profitability_summary.csv", index=False)
    descuentos.to_csv(carpeta_salida / "discount_summary.csv", index=False)
    prioritarios.to_csv(carpeta_salida / "priority_segments.csv", index=False)

    return resumen, descuentos, prioritarios
