"""Regras de leitura e classificação do indicador de Pedidos Decor."""

from __future__ import annotations

import re
import unicodedata
from datetime import date
from pathlib import Path
from typing import Iterable

import pandas as pd


SITUACOES = [
    "Entregue no prazo",
    "Entregue com atraso",
    "Atrasado",
    "Em aberto",
    "Aguardando Material",
    "Codificando Material",
    "Corte de Material",
    "Cancelado",
]

CORES = {
    "Entregue no prazo": "#2E7D32",
    "Entregue com atraso": "#4F81BD",
    "Atrasado": "#C93B2B",
    "Em aberto": "#7B93AC",
    "Aguardando Material": "#E9857A",
    "Codificando Material": "#4B5563",
    "Corte de Material": "#7DD3FC",
    "Cancelado": "#9CA3AF",
    "Estoque": "#FF9500",
    "Pedido": "#6366F1",
    "Ag. Pedido": "#8B5CF6",
}

MESES = [
    "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
    "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro",
]

ENTREGUE_STATUS = {"ENTREGUE", "FRESA CONV", "TORNO CONV", "AJUSTAGEM", "FCONV"}


def normalizar(texto: object) -> str:
    """Padroniza texto para localizar cabeçalhos e status sem acentos."""
    base = unicodedata.normalize("NFKD", str(texto or ""))
    base = "".join(char for char in base if not unicodedata.combining(char))
    return re.sub(r"\s+", " ", base).strip().upper()


def localizar_aba(caminho: str | Path) -> str:
    """Prioriza a aba BANCO DE DADOS, com alternativas seguras."""
    planilha = pd.ExcelFile(caminho)
    abas = planilha.sheet_names
    for aba in abas:
        if normalizar(aba) == "BANCO DE DADOS":
            return aba
    for termo in ("BANCO", "DECOR"):
        for aba in abas:
            if termo in normalizar(aba):
                return aba
    return abas[0]


def _coluna(frame: pd.DataFrame, alternativas: Iterable[str], indice_fallback: int) -> str:
    """Localiza uma coluna por cabeçalho; usa posição Excel como fallback."""
    mapa = {normalizar(coluna): coluna for coluna in frame.columns}
    for alternativa in alternativas:
        if normalizar(alternativa) in mapa:
            return mapa[normalizar(alternativa)]
    if indice_fallback < len(frame.columns):
        return frame.columns[indice_fallback]
    raise ValueError(
        f"A planilha não tem a coluna esperada: {', '.join(alternativas)}. "
        "Confira o cabeçalho e o layout da aba."
    )


def _quantidade(valor: object) -> float:
    if pd.isna(valor) or valor == "":
        return 0.0
    if isinstance(valor, str):
        texto = valor.strip().replace(".", "").replace(",", ".")
        try:
            return max(float(texto), 0.0)
        except ValueError:
            return 0.0
    try:
        return max(float(valor), 0.0)
    except (TypeError, ValueError):
        return 0.0


def classificar_situacao(status_raw: object, prazo: object, data_entrega: object, referencia: date | None = None) -> str:
    """Replica a regra operacional do dashboard online."""
    status = normalizar(status_raw)
    prazo_dt = pd.to_datetime(prazo, errors="coerce", dayfirst=True)
    entrega_dt = pd.to_datetime(data_entrega, errors="coerce", dayfirst=True)
    hoje = referencia or date.today()

    if "CANCEL" in status:
        return "Cancelado"
    if status == "ESTOQUE":
        return "Estoque"
    if status == "AGUARDANDO MATERIAL":
        return "Aguardando Material"
    if status == "CODIFICANDO MATERIAL":
        return "Codificando Material"
    if status == "CORTE DE MATERIAL":
        return "Corte de Material"
    if status in ENTREGUE_STATUS:
        if not pd.isna(entrega_dt) and not pd.isna(prazo_dt) and entrega_dt.date() <= prazo_dt.date():
            return "Entregue no prazo"
        return "Entregue com atraso"
    if not pd.isna(prazo_dt) and prazo_dt.date() < hoje:
        return "Atrasado"
    return "Em aberto"


def carregar_pedidos(caminho: str | Path, referencia: date | None = None) -> pd.DataFrame:
    """Lê a planilha e devolve dados normalizados para o dashboard."""
    aba = localizar_aba(caminho)
    bruto = pd.read_excel(caminho, sheet_name=aba, header=0, engine="openpyxl")
    bruto = bruto.dropna(how="all").copy()

    col_cliente = _coluna(bruto, ["CLIENTE"], 0)
    col_recebimento = _coluna(bruto, ["DATA RECEBIMENTO", "DATA DE RECEBIMENTO"], 1)
    col_prazo = _coluna(bruto, ["PRAZO DE ENTREGA", "PRAZO ENTREGA"], 2)
    col_produto = _coluna(bruto, ["PRODUTO"], 3)
    col_estoque = _coluna(bruto, ["QTD EM ESTOQUE", "ESTOQUE"], 4)
    col_codigo = _coluna(bruto, ["CODIGO", "CÓDIGO"], 5)
    col_descricao = _coluna(bruto, ["DESCRICAO", "DESCRIÇÃO"], 6)
    col_quantidade = _coluna(bruto, ["QTD", "QUANTIDADE"], 7)
    col_pedido = _coluna(bruto, ["PEDIDO"], 8)
    col_status = _coluna(bruto, ["STATUS REAL", "STATUS"], 11)
    col_entrega = _coluna(bruto, ["DATA DE ENTREGA", "ENTREGA"], 14)

    dados = pd.DataFrame({
        "linha": bruto.index + 2,
        "cliente": bruto[col_cliente].fillna("").astype(str).str.strip(),
        "data_recebimento": pd.to_datetime(bruto[col_recebimento], errors="coerce", dayfirst=True),
        "prazo_entrega": pd.to_datetime(bruto[col_prazo], errors="coerce", dayfirst=True),
        "produto": bruto[col_produto].fillna("").astype(str).str.strip(),
        "estoque": bruto[col_estoque].fillna("").astype(str).str.strip(),
        "codigo": bruto[col_codigo].fillna("").astype(str).str.strip(),
        "descricao": bruto[col_descricao].fillna("").astype(str).str.strip(),
        "quantidade": bruto[col_quantidade].map(_quantidade),
        "pedido": bruto[col_pedido].fillna("").astype(str).str.strip(),
        "status_raw": bruto[col_status].map(normalizar),
        "data_entrega": pd.to_datetime(bruto[col_entrega], errors="coerce", dayfirst=True),
    })

    dados = dados[(dados["cliente"] != "") & dados["data_recebimento"].notna()].copy()
    dados["ano"] = dados["data_recebimento"].dt.year.astype(int)
    dados["mes"] = dados["data_recebimento"].dt.month.astype(int)
    dados["mes_nome"] = dados["mes"].map(dict(enumerate(MESES, start=1)))
    dados["tipo_pedido"] = dados["pedido"].map(
        lambda valor: "Ag. Pedido" if normalizar(valor) == "AG. PEDIDO" else "Pedido"
    )
    dados["situacao"] = dados.apply(
        lambda linha: classificar_situacao(
            linha["status_raw"], linha["prazo_entrega"], linha["data_entrega"], referencia
        ),
        axis=1,
    )
    return dados


def resumo_situacoes(dados: pd.DataFrame) -> pd.DataFrame:
    """Totaliza peças e linhas em cada situação."""
    resumo = dados.groupby("situacao", as_index=False).agg(
        pecas=("quantidade", "sum"), linhas=("linha", "count")
    )
    completo = pd.DataFrame({"situacao": SITUACOES + ["Estoque"]})
    return completo.merge(resumo, on="situacao", how="left").fillna({"pecas": 0, "linhas": 0})


def resumo_mensal(dados: pd.DataFrame) -> pd.DataFrame:
    """Gera a tabela mensal de peças por situação."""
    mensal = dados[dados["situacao"].isin(SITUACOES)].pivot_table(
        index="mes", columns="situacao", values="quantidade", aggfunc="sum", fill_value=0
    )
    mensal = mensal.reindex(index=range(1, 13), columns=SITUACOES, fill_value=0)
    mensal.insert(0, "Mês", MESES)
    mensal["Total"] = mensal[SITUACOES].sum(axis=1)
    return mensal
