"""Testes das regras críticas do indicador."""

from datetime import date
import unittest

from indicador_core import classificar_situacao, normalizar


class TestIndicadorCore(unittest.TestCase):
    def test_status_operacionais_proprios(self):
        referencia = date(2026, 8, 12)
        self.assertEqual(classificar_situacao("AGUARDANDO MATERIAL", "01/01/2026", None, referencia), "Aguardando Material")
        self.assertEqual(classificar_situacao("CODIFICANDO MATERIAL", "01/01/2026", None, referencia), "Codificando Material")
        self.assertEqual(classificar_situacao("CORTE DE MATERIAL", "01/01/2026", None, referencia), "Corte de Material")

    def test_entrega_no_prazo_e_com_atraso(self):
        referencia = date(2026, 8, 12)
        self.assertEqual(classificar_situacao("ENTREGUE", "10/08/2026", "09/08/2026", referencia), "Entregue no prazo")
        self.assertEqual(classificar_situacao("ENTREGUE", "10/08/2026", "11/08/2026", referencia), "Entregue com atraso")

    def test_normalizacao(self):
        self.assertEqual(normalizar("  CÓDIFICANDO   MATERIAL  "), "CODIFICANDO MATERIAL")


if __name__ == "__main__":
    unittest.main()
