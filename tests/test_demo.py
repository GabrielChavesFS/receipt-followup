import shutil
import tempfile
import unittest
from pathlib import Path

from receipt_followup import renderizar, triar

DADOS = Path(__file__).resolve().parents[1] / "exemplos"


class TriagemTest(unittest.TestCase):
    def test_saldos_duplicidade_e_agrupamento(self):
        grupos, _ = triar(DADOS)
        self.assertEqual(grupos, {
            "Unidade Horizonte": [("IT-101", "RM-01", 20, 0, 20), ("IT-102", "RM-01", 12, 5, 7)],
            "Unidade Vale": [("IT-105", "RM-01", 8, 3, 5)],
        })

    def test_romaneio_ausente_e_recebimento_completo(self):
        grupos, revisoes = triar(DADOS)
        self.assertEqual(revisoes, {"IT-104": "Romaneio ausente ou situação inconsistente"})
        self.assertNotIn("IT-103", renderizar(grupos))
        self.assertNotIn("IT-104", renderizar(grupos))

    def test_conflito_e_quantidade_invalida(self):
        with tempfile.TemporaryDirectory() as diretorio:
            pasta = Path(diretorio) / "dados"
            shutil.copytree(DADOS, pasta)
            vinculos = pasta / "vinculos.csv"
            texto = vinculos.read_text(encoding="utf-8").replace("IT-105,RM-01,3", "IT-105,RM-01,9")
            vinculos.write_text(texto + "IT-102,RM-01,6\n", encoding="utf-8")
            _, revisoes = triar(pasta)
            self.assertEqual(revisoes["IT-102"], "Vínculo ausente ou ambíguo")
            self.assertEqual(revisoes["IT-105"], "Quantidade inválida")

    def test_html_escapa_campos_e_sinaliza_saldo(self):
        pagina = renderizar({"<Unidade>": [("<item>", "RM-1", 8, 3, 5)]})
        self.assertIn("&lt;Unidade&gt;", pagina)
        self.assertIn("&lt;item&gt;", pagina)
        self.assertIn("<td>5</td>", pagina)
