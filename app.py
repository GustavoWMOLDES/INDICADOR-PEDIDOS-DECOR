"""Dashboard Python para o indicador de Pedidos Decor.

Execução: streamlit run app.py
"""

from __future__ import annotations

from datetime import date

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from indicador_core import CORES, MESES, SITUACOES, carregar_pedidos, resumo_mensal, resumo_situacoes


st.set_page_config(page_title="Wheaton Brasil | Pedidos Decor", page_icon="W", layout="wide")

st.markdown(
    """
    <style>
      .stApp { background: #F6F8FC; }
      h1, h2, h3 { color: #132B52; }
      [data-testid="stMetric"] { background: #FFF; border-radius: 12px; border: 1px solid #E2E8F0; padding: 14px; }
      [data-testid="stMetricLabel"] { color: #64748B; font-weight: 700; text-transform: uppercase; font-size: .72rem; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def ler_arquivo(conteudo: bytes, nome: str) -> pd.DataFrame:
    """Grava o upload temporariamente para o leitor robusto de Excel."""
    from tempfile import NamedTemporaryFile

    with NamedTemporaryFile(suffix=".xlsx", delete=False) as arquivo:
        arquivo.write(conteudo)
        caminho = arquivo.name
    return carregar_pedidos(caminho, referencia=date.today())


def fmt(valor: float) -> str:
    return f"{valor:,.0f}".replace(",", ".")


def percentual(valor: float, total: float) -> str:
    return f"{(valor / total * 100) if total else 0:.1f}%"


def card(coluna, titulo: str, pecas: float, linhas: int, total: float, cor: str, descricao: str):
    with coluna:
        st.markdown(f"<div style='border-top:3px solid {cor}; border-radius:12px; background:#fff; padding:14px; border-left:1px solid #E2E8F0; border-right:1px solid #E2E8F0; border-bottom:1px solid #E2E8F0'>", unsafe_allow_html=True)
        st.caption(titulo.upper())
        st.markdown(f"<div style='font-size:2rem; line-height:1; color:{cor}; font-weight:800'>{fmt(pecas)}</div>", unsafe_allow_html=True)
        st.markdown(f"<div style='color:{cor}; font-weight:700; margin-top:6px'>{percentual(pecas, total)}</div>", unsafe_allow_html=True)
        st.caption(f"{linhas} linhas · {descricao}")
        st.markdown("</div>", unsafe_allow_html=True)


st.markdown("**INDICADOR DE CARTEIRA · PEDIDOS DECOR**")
titulo, seletor = st.columns([4, 1])
with titulo:
    st.title("Controle de Pedidos — Decor")
    st.caption("Distribuição pela data de recebimento. O prazo é usado para avaliar entregas e atrasos.")

arquivo = st.sidebar.file_uploader("Atualizar dados", type=["xlsx"], help="Envie o banco de dados atualizado em Excel.")
if arquivo is None:
    st.info("Envie a planilha Excel no menu lateral para iniciar o indicador.")
    st.stop()

try:
    dados = ler_arquivo(arquivo.getvalue(), arquivo.name)
except Exception as erro:
    st.error(f"Não foi possível ler a planilha: {erro}")
    st.stop()

anos = sorted(dados["ano"].unique().tolist())
with seletor:
    ano = st.selectbox("Ano", anos, index=len(anos) - 1)

base = dados[dados["ano"] == ano].copy()
total = base["quantidade"].sum()
resumo = resumo_situacoes(base).set_index("situacao")
tipo = base.groupby("tipo_pedido").agg(pecas=("quantidade", "sum"), linhas=("linha", "count"))

st.markdown(f"### Total de peças · {ano}: **{fmt(total)}**")

ordem_cards = [
    ("Entregue no prazo", "dentro do prazo"),
    ("Entregue com atraso", "entregue após o prazo"),
    ("Atrasado", "prazo vencido"),
    ("Em aberto", "dentro do prazo"),
    ("Aguardando Material", "aguardando material"),
    ("Codificando Material", "codificando material"),
    ("Corte de Material", "corte de material"),
    ("Cancelado", "pedidos cancelados"),
    ("Estoque", "peças em estoque"),
]

for inicio in range(0, len(ordem_cards), 5):
    colunas = st.columns(5)
    for coluna, (situacao, descricao) in zip(colunas, ordem_cards[inicio:inicio + 5]):
        linha = resumo.loc[situacao]
        card(coluna, situacao, linha["pecas"], int(linha["linhas"]), total, CORES[situacao], descricao)

col_pedido, col_ag = st.columns(2)
for coluna, nome in ((col_pedido, "Pedido"), (col_ag, "Ag. Pedido")):
    linha = tipo.loc[nome] if nome in tipo.index else pd.Series({"pecas": 0, "linhas": 0})
    card(coluna, nome, linha["pecas"], int(linha["linhas"]), total, CORES[nome], "com pedido" if nome == "Pedido" else "aguardando pedido")

st.divider()
esquerda, direita = st.columns(2)

with esquerda:
    mensal = resumo_mensal(base)
    mensal_grafico = mensal[mensal["Total"] > 0].melt(id_vars=["Mês", "Total"], value_vars=SITUACOES, var_name="Situação", value_name="Peças")
    fig_mensal = px.bar(
        mensal_grafico, x="Mês", y="Peças", color="Situação", barmode="stack",
        color_discrete_map=CORES, category_orders={"Mês": MESES, "Situação": SITUACOES},
        title="Peças por mês × situação",
    )
    fig_mensal.update_layout(legend_title_text="", margin=dict(l=0, r=0, t=45, b=0), paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF")
    st.plotly_chart(fig_mensal, use_container_width=True)

with direita:
    donut = resumo.loc[SITUACOES].reset_index()
    donut = donut[donut["pecas"] > 0]
    fig_donut = px.pie(donut, names="situacao", values="pecas", hole=.58, color="situacao", color_discrete_map=CORES, title="Situação geral")
    fig_donut.update_layout(margin=dict(l=0, r=0, t=45, b=0), paper_bgcolor="#FFFFFF")
    st.plotly_chart(fig_donut, use_container_width=True)

st.subheader("Resumo mensal")
mensal_exibicao = resumo_mensal(base)
for coluna in SITUACOES + ["Total"]:
    mensal_exibicao[coluna] = mensal_exibicao[coluna].map(fmt)
st.dataframe(mensal_exibicao, use_container_width=True, hide_index=True)

st.subheader("Detalhamento das peças")
filtro_mes, filtro_situacao, busca = st.columns([1, 1, 2])
with filtro_mes:
    mes = st.selectbox("Mês", ["Todos"] + MESES)
with filtro_situacao:
    situacao = st.selectbox("Situação", ["Todas"] + SITUACOES)
with busca:
    termo = st.text_input("Buscar código, descrição ou pedido")

detalhe = base.copy()
if mes != "Todos":
    detalhe = detalhe[detalhe["mes_nome"] == mes]
if situacao != "Todas":
    detalhe = detalhe[detalhe["situacao"] == situacao]
if termo.strip():
    padrao = termo.strip()
    mascara = detalhe[["codigo", "descricao", "pedido", "cliente"]].astype(str).apply(lambda coluna: coluna.str.contains(padrao, case=False, na=False, regex=False))
    detalhe = detalhe[mascara.any(axis=1)]

st.caption(f"{len(detalhe)} linhas · {fmt(detalhe['quantidade'].sum())} peças")
exibir = detalhe[["cliente", "codigo", "descricao", "pedido", "data_recebimento", "prazo_entrega", "status_raw", "situacao", "quantidade"]].rename(columns={
    "data_recebimento": "Recebimento", "prazo_entrega": "Prazo", "status_raw": "Status", "situacao": "Situação", "quantidade": "Qtd"
})
st.dataframe(exibir, use_container_width=True, hide_index=True, height=520)

st.caption("Desenvolvido por Gustavo Venerano PCP")
