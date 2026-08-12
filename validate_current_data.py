"""Valida a leitura da planilha atual pelo núcleo Python."""

from pathlib import Path

from indicador_core import carregar_pedidos


ARQUIVO = Path("/home/ubuntu/upload/bancodedados(decor).xlsx")


def main() -> None:
    dados = carregar_pedidos(ARQUIVO)
    assert len(dados) > 0, "Nenhuma linha foi lida da planilha."
    assert {"Codificando Material", "Corte de Material", "Aguardando Material"}.issubset(set(dados["situacao"])), "Status operacionais esperados não foram encontrados."
    anos = dados.groupby("ano")["quantidade"].sum().round(0).astype(int).to_dict()
    situacoes_2026 = dados[dados["ano"] == 2026].groupby("situacao")["quantidade"].sum().round(0).astype(int).to_dict()
    print({"linhas": len(dados), "pecas_por_ano": anos, "situacoes_2026": situacoes_2026})


if __name__ == "__main__":
    main()
