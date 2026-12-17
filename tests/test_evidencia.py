import unittest
from pathlib import Path

import evidencia_email as e


class EvidenciaTest(unittest.TestCase):
    def test_conteudo_calculado_e_artefato_coincidente(self):
        pagina = e.gerar()
        html = Path(__file__).resolve().parents[1] / "exemplos" / "cobranca.html"
        self.assertEqual(html.read_text(encoding="utf-8"), pagina)
        itens = e.registros()
        amostra = e.amostrar(itens)
        self.assertEqual(len(amostra), 10)
        self.assertEqual({i[-1] > 0 for i in amostra}, {False, True})
        self.assertEqual(len({i[0] for i in amostra}), 10)
        self.assertTrue(all(0 <= i[-1] < i[-2] for i in itens))
        parcial = sum(i[-1] > 0 for i in itens)
        self.assertIn(f"Recebidos parcialmente<strong>{parcial}</strong>", pagina)
        self.assertIn(f"Aguardando recebimento<strong>{len(itens) - parcial}</strong>", pagina)
        self.assertIn(f"Total de itens pendentes<strong>{len(itens)}</strong>", pagina)
        for item in amostra:
            situacao = "Recebido parcialmente" if item[-1] else "Aguardando recebimento"
            self.assertIn(f"<td>{item[-2] - item[-1]}</td><td>{situacao}</td>", pagina)
