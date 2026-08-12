# Indicador de Pedidos Decor em Python

Esta versão reproduz a lógica principal do indicador online em um dashboard Python com **Streamlit**. Ela lê a planilha Excel, reconhece a aba `BANCO DE DADOS`, aplica os status operacionais e permite filtrar os resultados por ano, mês, situação e texto.

## Pré-requisitos

Instale o Python 3.10 ou mais recente. Abra o terminal na pasta deste projeto e execute:

```bash
pip install -r requirements.txt
```

## Como executar

```bash
streamlit run app.py
```

O terminal exibirá um endereço, geralmente `http://localhost:8501`. Abra-o no navegador e carregue o arquivo `bancodedados(decor).xlsx` no menu lateral.

## Regras implementadas

| Elemento | Regra |
|---|---|
| Ano e mês | Coluna **B — Data de recebimento** |
| Prazo | Coluna **C — Prazo de entrega** |
| Quantidade de peças | Coluna **H — QTD** |
| Pedido | Coluna **I — PEDIDO** |
| Status operacional | Coluna **L — Status real** |
| Data de entrega | Coluna **O — Data de entrega** |
| Ag. Pedido | Somente valor literal `AG. PEDIDO` na coluna I |
| Entregue no prazo | Data de entrega menor ou igual ao prazo |

O programa cria situações próprias para **Aguardando Material**, **Codificando Material** e **Corte de Material**, além de Estoque, Cancelado, Entregue, Atrasado e Em aberto.

## Verificação das regras

```bash
python -m unittest test_indicador_core.py
```

## Publicação online

O pacote já está preparado para o Streamlit Community Cloud. Siga o guia detalhado em [DEPLOY_STREAMLIT.md](DEPLOY_STREAMLIT.md) para enviar os arquivos ao GitHub e criar o link público do dashboard.
