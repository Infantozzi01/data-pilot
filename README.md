# Data Pilot — Painel de Vendas com Agente de IA

Aplicação em Python que combina análise de dados clássica (**Pandas + Plotly + Streamlit**) com um agente conversacional conectado ao **OpenRouter** usando *Function Calling* (chamada de ferramentas). A regra central é simples: **o Python calcula todas as métricas e a IA apenas interpreta e explica**, evitando números inventados.

## Origem dos Dados

O projeto consome a base `data/sales.csv` (vendas de uma loja com colunas de pedido, data, cliente, cidade, categoria, quantidade, preço unitário e status). O script `prepare_data.py` limpa os registros, padroniza o status, remove duplicados, calcula a receita e gera `data/sales_clean.csv` com separador `;` e vírgula como decimal.

## Demonstração

### Painel de Vendas
![Painel de Vendas](painel.png)

### Conversa com os Dados (Function Calling)
![Conversa com os Dados](chat.png)

## Como Instalar e Executar

1. Crie e ative o ambiente virtual:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
