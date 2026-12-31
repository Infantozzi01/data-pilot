import plotly.express as px
import streamlit as st
from prepare_data import CLEAN_PATH, preparar_dados
import metrics
from agent import responder_pergunta

st.set_page_config(page_title="Data Pilot", page_icon="📊", layout="wide")

if not CLEAN_PATH.exists():
    preparar_dados()

df = metrics.carregar_dados()

st.sidebar.title("Data Pilot")
menu = st.sidebar.radio("Navegação", ["Painel de Vendas", "Conversa com os Dados"])

if menu == "Painel de Vendas":
    st.title("Painel de Vendas")

    categorias = ["Todas"] + sorted(df["category"].dropna().unique().tolist())
    cat_selecionada = st.sidebar.selectbox("Filtrar por categoria", categorias)

    df_view = df if cat_selecionada == "Todas" else df[df["category"] == cat_selecionada]

    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("Receita Total", f"R$ {metrics.get_receita_total(df_view):,.2f}")
    c2.metric("Pedidos Concluídos", metrics.get_total_pedidos(df_view))
    c3.metric("Ticket Médio", f"R$ {metrics.get_ticket_medio(df_view):,.2f}")
    c4.metric("Receita Média / Cliente", f"R$ {metrics.get_receita_media_por_cliente(df_view):,.2f}")
    c5.metric("Taxa de Cancelamento", f"{metrics.get_taxa_cancelamento(df_view):.2f}%")

    col_esq, col_dir = st.columns(2)

    with col_esq:
        mensal = metrics.get_receita_mensal(df_view)
        fig_mes = px.bar(
            mensal,
            x="ano_mes",
            y="receita",
            title="Receita por Mês (Pedidos Concluídos)",
            labels={"ano_mes": "Mês", "receita": "Receita (R$)"},
        )
        st.plotly_chart(fig_mes, use_container_width=True)

    with col_dir:
        cidades = metrics.get_top_cidades(df_view, top_n=5)
        fig_cid = px.bar(
            cidades,
            x="receita",
            y="city",
            orientation="h",
            title="Top 5 Cidades por Receita",
            labels={"city": "Cidade", "receita": "Receita (R$)"},
        )
        fig_cid.update_layout(yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(fig_cid, use_container_width=True)

else:
    st.title("Conversa com os Dados")
    st.caption("Pergunte em português. O modelo escolhe as ferramentas Python para calcular sem inventar números.")

    if "historico" not in st.session_state:
        st.session_state.historico = []

    for item in st.session_state.historico:
        with st.chat_message(item["role"]):
            st.write(item["content"])
            if item.get("tools"):
                st.caption(f"Ferramentas chamadas: {', '.join(item['tools'])}")

    pergunta = st.chat_input("Ex.: Qual a receita média por cliente e o top 3 cidades?")
    if pergunta:
        st.session_state.historico.append({"role": "user", "content": pergunta})
        with st.chat_message("user"):
            st.write(pergunta)

        with st.chat_message("assistant"):
            with st.spinner("Consultando métricas..."):
                texto, tools = responder_pergunta(pergunta, df)
            st.write(texto)
            if tools:
                st.caption(f"Ferramentas chamadas: {', '.join(tools)}")

        st.session_state.historico.append({"role": "assistant", "content": texto, "tools": tools})
