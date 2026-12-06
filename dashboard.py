
import pandas as pd
import plotly.express as px
import streamlit as st

from assistente.database.db_service import get_interactions


# --------------------------------------------------
# CONFIGURAÇÃO
# --------------------------------------------------

st.set_page_config(
    page_title="Painel Analítico",
    page_icon="📊",
    layout="wide"
)


# --------------------------------------------------
# ESTILO
# --------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #F4F7FC;
    }

    .main .block-container {
        max-width: 1250px;
        padding-top: 2rem;
    }

    h1, h2, h3 {
        color: #123B70;
    }

    div[data-testid="stMetric"] {
        background-color: white;
        padding: 20px;
        border-radius: 12px;
        border: 1px solid #E1E8F2;
    }
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# CABEÇALHO
# --------------------------------------------------

st.title("📊 Painel Analítico")
st.caption(
    "Monitoramento de utilização e desempenho do Assistente Digital"
)

st.divider()


# --------------------------------------------------
# CARREGAMENTO DOS DADOS
# --------------------------------------------------

interactions = get_interactions()

if not interactions:
    st.info("Ainda não existem interações registradas no sistema.")
    st.stop()

df = pd.DataFrame(interactions)

df["data_hora"] = pd.to_datetime(
    df["data_hora"],
    errors="coerce"
)

df["tempo_resposta"] = pd.to_numeric(
    df["tempo_resposta"],
    errors="coerce"
)

df = df.dropna(subset=["data_hora", "tempo_resposta"])


# --------------------------------------------------
# FILTROS
# --------------------------------------------------

with st.sidebar:
    st.header("Filtros")

    incluir_testes = st.checkbox(
        "Incluir os 3 registros iniciais de teste",
        value=False
    )

    st.caption(
        "Os três primeiros registros foram criados durante "
        "os testes iniciais do banco de dados."
    )

if not incluir_testes:
    df = df[df["id"] > 3]

if df.empty:
    st.warning("Não há interações disponíveis para os filtros selecionados.")
    st.stop()


# --------------------------------------------------
# INDICADORES
# --------------------------------------------------

total_interacoes = len(df)

tempo_medio = df["tempo_resposta"].mean()

total_categorias = df["categoria"].nunique()

total_erros = (df["status"] == "erro").sum()

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total de interações",
    total_interacoes
)

col2.metric(
    "Tempo médio de resposta",
    f"{tempo_medio:.2f} s"
)

col3.metric(
    "Categorias utilizadas",
    total_categorias
)

col4.metric(
    "Interações com erro",
    int(total_erros)
)


st.divider()


# --------------------------------------------------
# GRÁFICO: CATEGORIAS
# --------------------------------------------------

st.subheader("Categorias mais procuradas")

categorias = (
    df["categoria"]
    .value_counts()
    .reset_index()
)

categorias.columns = ["Categoria", "Quantidade"]

fig_categorias = px.bar(
    categorias,
    x="Categoria",
    y="Quantidade",
    text="Quantidade",
    color="Categoria",
    title="Distribuição por categoria"
)

fig_categorias.update_layout(
    showlegend=False,
    plot_bgcolor="white",
    paper_bgcolor="white",
    xaxis_title="Categoria",
    yaxis_title="Quantidade"
)

st.plotly_chart(
    fig_categorias,
    use_container_width=True
)


# --------------------------------------------------
# GRÁFICO: EVOLUÇÃO DAS INTERAÇÕES
# --------------------------------------------------

st.subheader("Evolução das interações")

evolucao = (
    df.groupby(df["data_hora"].dt.strftime("%d/%m/%Y %H:%M"))
    .size()
    .reset_index(name="Quantidade")
)

evolucao.columns = ["Data e hora", "Quantidade"]

fig_evolucao = px.line(
    evolucao,
    x="Data e hora",
    y="Quantidade",
    markers=True,
    title="Interações registradas ao longo do tempo"
)

fig_evolucao.update_layout(
    plot_bgcolor="white",
    paper_bgcolor="white",
    xaxis_title="Data e hora",
    yaxis_title="Quantidade"
)

st.plotly_chart(
    fig_evolucao,
    use_container_width=True
)


# --------------------------------------------------
# GRÁFICOS: STATUS E TEMPO DE RESPOSTA
# --------------------------------------------------

col_esquerda, col_direita = st.columns(2)

with col_esquerda:
    st.subheader("Status das interações")

    status = (
        df["status"]
        .value_counts()
        .reset_index()
    )

    status.columns = ["Status", "Quantidade"]

    fig_status = px.pie(
        status,
        names="Status",
        values="Quantidade",
        hole=0.45,
        title="Distribuição dos atendimentos"
    )

    st.plotly_chart(
        fig_status,
        use_container_width=True
    )

with col_direita:
    st.subheader("Tempo de resposta")

    fig_tempo = px.bar(
        df.sort_values("id"),
        x="id",
        y="tempo_resposta",
        color="categoria",
        title="Tempo de resposta por interação",
        labels={
            "id": "Interação",
            "tempo_resposta": "Tempo (segundos)",
            "categoria": "Categoria"
        }
    )

    st.plotly_chart(
        fig_tempo,
        use_container_width=True
    )


# --------------------------------------------------
# TABELA DE INTERAÇÕES
# --------------------------------------------------

st.divider()

st.subheader("Histórico de interações")

historico = df.sort_values(
    "data_hora",
    ascending=False
).copy()

historico["data_hora"] = historico["data_hora"].dt.strftime(
    "%d/%m/%Y %H:%M:%S"
)

historico = historico.rename(columns={
    "id": "ID",
    "categoria": "Categoria",
    "tamanho_mensagem": "Tamanho da mensagem",
    "tempo_resposta": "Tempo de resposta (s)",
    "status": "Status",
    "data_hora": "Data e hora"
})

st.dataframe(
    historico[
        [
            "ID",
            "Categoria",
            "Tamanho da mensagem",
            "Tempo de resposta (s)",
            "Status",
            "Data e hora"
        ]
    ],
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Dados atualizados a partir do banco de dados SQLite do projeto."
)
