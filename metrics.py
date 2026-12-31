from pathlib import Path
import pandas as pd

CLEAN_PATH = Path("data/sales_clean.csv")


def carregar_dados() -> pd.DataFrame:
    df = pd.read_csv(CLEAN_PATH, sep=";", decimal=",")
    df["order_date"] = pd.to_datetime(df["order_date"])
    return df


def _apenas_concluidos(df: pd.DataFrame) -> pd.DataFrame:
    return df[df["status"] == "concluido"]


def get_receita_total(df: pd.DataFrame) -> float:
    return round(float(_apenas_concluidos(df)["receita"].sum()), 2)


def get_total_pedidos(df: pd.DataFrame) -> int:
    return int(_apenas_concluidos(df)["order_id"].nunique())


def get_ticket_medio(df: pd.DataFrame) -> float:
    pedidos = get_total_pedidos(df)
    if pedidos == 0:
        return 0.0
    return round(get_receita_total(df) / pedidos, 2)


def get_clientes_unicos(df: pd.DataFrame) -> int:
    return int(_apenas_concluidos(df)["customer_id"].nunique())


def get_taxa_cancelamento(df: pd.DataFrame) -> float:
    total = df["order_id"].nunique()
    if total == 0:
        return 0.0
    cancelados = df[df["status"] == "cancelado"]["order_id"].nunique()
    return round((cancelados / total) * 100, 2)


def get_receita_media_por_cliente(df: pd.DataFrame) -> float:
    """Evolução: nova métrica calculada sobre pedidos concluídos."""
    clientes = get_clientes_unicos(df)
    if clientes == 0:
        return 0.0
    return round(get_receita_total(df) / clientes, 2)


def get_receita_mensal(df: pd.DataFrame) -> pd.DataFrame:
    return (
        _apenas_concluidos(df)
        .groupby("ano_mes", as_index=False)["receita"]
        .sum()
        .sort_values("ano_mes")
    )


def get_top_cidades(df: pd.DataFrame, top_n: int = 5) -> pd.DataFrame:
    """Evolução: ranking das cidades que mais vendem."""
    return (
        _apenas_concluidos(df)
        .groupby("city", as_index=False)["receita"]
        .sum()
        .sort_values("receita", ascending=False)
        .head(top_n)
    )


def get_vendas_por_periodo(df: pd.DataFrame, data_inicio: str, data_fim: str) -> dict:
    """Evolução: ferramenta com parâmetros de data."""
    mask = (df["order_date"] >= pd.to_datetime(data_inicio)) & (
        df["order_date"] <= pd.to_datetime(data_fim)
    )
    filtrado = df[mask]
    return {
        "data_inicio": data_inicio,
        "data_fim": data_fim,
        "receita_total": get_receita_total(filtrado),
        "total_pedidos": get_total_pedidos(filtrado),
        "ticket_medio": get_ticket_medio(filtrado),
    }
