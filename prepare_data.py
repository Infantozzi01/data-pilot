from pathlib import Path
import pandas as pd

RAW_PATH = Path("data/sales.csv")
CLEAN_PATH = Path("data/sales_clean.csv")


def gerar_base_exemplo_se_nao_existir() -> None:
    """Gera um CSV de exemplo caso você ainda não tenha baixado o sales.csv da aula."""
    if RAW_PATH.exists():
        return
    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    dados = [
        {"order_id": 1001, "order_date": "2025-01-05", "customer_id": "C001", "city": "São Paulo", "category": "Eletrônicos", "quantity": 1, "unit_price": 2500.00, "status": "concluido"},
        {"order_id": 1002, "order_date": "2025-01-12", "customer_id": "C002", "city": "Rio de Janeiro", "category": "Móveis", "quantity": 2, "unit_price": 450.00, "status": "Concluído"},
        {"order_id": 1003, "order_date": "2025-01-18", "customer_id": "C003", "city": "Belo Horizonte", "category": "Eletrônicos", "quantity": 1, "unit_price": 1200.00, "status": "cancelado"},
        {"order_id": 1004, "order_date": "2025-02-02", "customer_id": "C001", "city": "São Paulo", "category": "Escritório", "quantity": 5, "unit_price": 80.00, "status": "concluído"},
        {"order_id": 1005, "order_date": "2025-02-14", "customer_id": "C004", "city": "Curitiba", "category": "Móveis", "quantity": 1, "unit_price": 1800.00, "status": "CONCLUIDO"},
        {"order_id": 1006, "order_date": "2025-03-03", "customer_id": "C005", "city": "Porto Alegre", "category": "Eletrônicos", "quantity": 2, "unit_price": 900.00, "status": "concluido"},
        {"order_id": 1007, "order_date": "2025-03-19", "customer_id": "C002", "city": "Rio de Janeiro", "category": "Escritório", "quantity": 3, "unit_price": 120.00, "status": "concluido"},
        {"order_id": 1008, "order_date": "2025-04-08", "customer_id": "C006", "city": "São Paulo", "category": "Móveis", "quantity": 1, "unit_price": 2200.00, "status": "concluido"},
        {"order_id": 1009, "order_date": "2025-04-21", "customer_id": "C007", "city": "Salvador", "category": "Eletrônicos", "quantity": 1, "unit_price": 1500.00, "status": "cancelado"},
        {"order_id": 1010, "order_date": "2025-05-10", "customer_id": "C004", "city": "Curitiba", "category": "Escritório", "quantity": 4, "unit_price": 95.00, "status": "concluido"},
    ]
    pd.DataFrame(dados).to_csv(RAW_PATH, index=False)


def preparar_dados() -> pd.DataFrame:
    gerar_base_exemplo_se_nao_existir()
    df = pd.read_csv(RAW_PATH)

    # Remove duplicados
    df = df.drop_duplicates().copy()

    # Converte datas
    df["order_date"] = pd.to_datetime(df["order_date"], errors="coerce")
    df = df.dropna(subset=["order_date"])

    # Padroniza status (minúsculo e sem acento)
    df["status"] = (
        df["status"]
        .astype(str)
        .str.strip()
        .str.lower()
        .str.replace("í", "i", regex=False)
        .str.replace("á", "a", regex=False)
    )

    # Cria coluna de receita
    df["receita"] = df["quantity"].astype(float) * df["unit_price"].astype(float)
    df["ano_mes"] = df["order_date"].dt.to_period("M").astype(str)

    # Salva limpo com ';' como separador e ',' como decimal
    CLEAN_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEAN_PATH, sep=";", decimal=",", index=False)
    print(f"Dados limpos salvos em {CLEAN_PATH} ({len(df)} linhas).")
    return df


if __name__ == "__main__":
    preparar_dados()
