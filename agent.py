import json
import os
from dotenv import load_dotenv
from openai import OpenAI
import metrics

load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY", "")
MODEL = os.getenv("OPENROUTER_MODEL", "openrouter/free")

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_receita_total",
            "description": "Retorna a receita total de pedidos concluídos.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_total_pedidos",
            "description": "Retorna o número total de pedidos concluídos.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_ticket_medio",
            "description": "Retorna o ticket médio (receita média por pedido concluído).",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_clientes_unicos",
            "description": "Retorna a quantidade de clientes únicos com pedidos concluídos.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_taxa_cancelamento",
            "description": "Retorna a taxa percentual de pedidos cancelados.",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_receita_media_por_cliente",
            "description": "Retorna a receita média gasta por cliente único (pedidos concluídos).",
            "parameters": {"type": "object", "properties": {}},
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_top_cidades",
            "description": "Retorna o ranking das cidades com maior receita em pedidos concluídos.",
            "parameters": {
                "type": "object",
                "properties": {
                    "top_n": {
                        "type": "integer",
                        "description": "Quantidade de cidades no ranking (padrão 5).",
                    }
                },
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_vendas_por_periodo",
            "description": "Calcula receita, pedidos e ticket médio em um intervalo de datas.",
            "parameters": {
                "type": "object",
                "properties": {
                    "data_inicio": {"type": "string", "description": "Data inicial no formato YYYY-MM-DD."},
                    "data_fim": {"type": "string", "description": "Data final no formato YYYY-MM-DD."},
                },
                "required": ["data_inicio", "data_fim"],
            },
        },
    },
]


def executar_ferramenta(nome: str, argumentos: dict, df) -> str:
    mapa = {
        "get_receita_total": lambda: metrics.get_receita_total(df),
        "get_total_pedidos": lambda: metrics.get_total_pedidos(df),
        "get_ticket_medio": lambda: metrics.get_ticket_medio(df),
        "get_clientes_unicos": lambda: metrics.get_clientes_unicos(df),
        "get_taxa_cancelamento": lambda: metrics.get_taxa_cancelamento(df),
        "get_receita_media_por_cliente": lambda: metrics.get_receita_media_por_cliente(df),
        "get_top_cidades": lambda: metrics.get_top_cidades(df, argumentos.get("top_n", 5)).to_dict(orient="records"),
        "get_vendas_por_periodo": lambda: metrics.get_vendas_por_periodo(
            df, argumentos["data_inicio"], argumentos["data_fim"]
        ),
    }
    if nome not in mapa:
        return json.dumps({"erro": f"Ferramenta '{nome}' não encontrada."})
    resultado = mapa[nome]()
    return json.dumps({"resultado": resultado}, ensure_ascii=False)


def responder_pergunta(pergunta: str, df) -> tuple[str, list[str]]:
    if not API_KEY:
        return "Configure a variável OPENROUTER_API_KEY no arquivo .env para usar o chat.", []

    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=API_KEY)
    mensagens = [
        {
            "role": "system",
            "content": (
                "Você é o Data Pilot, um assistente analítico de vendas. "
                "Nunca invente números: sempre chame as ferramentas disponíveis para obter os dados "
                "e responda em português de forma clara e objetiva."
            ),
        },
        {"role": "user", "content": pergunta},
    ]

    resposta = client.chat.completions.create(
        model=MODEL,
        messages=mensagens,
        tools=TOOLS,
        tool_choice="auto",
    )

    msg = resposta.choices[0].message
    ferramentas_usadas = []

    if msg.tool_calls:
        mensagens.append(msg)
        for call in msg.tool_calls:
            nome = call.function.name
            args = json.loads(call.function.arguments or "{}")
            ferramentas_usadas.append(f"{nome}({args})" if args else f"{nome}()")
            saida = executar_ferramenta(nome, args, df)
            mensagens.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": saida,
                }
            )

        resposta_final = client.chat.completions.create(
            model=MODEL,
            messages=mensagens,
        )
        return resposta_final.choices[0].message.content, ferramentas_usadas

    return msg.content or "Não consegui gerar uma resposta.", ferramentas_usadas
