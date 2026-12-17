import unittest
from datetime import datetime, timedelta
from pathlib import Path
from analisar import analisar, relatorio


def evento(segundo, conta="a", origem="local", servico="FTP", resultado="falha"):
    return datetime(2026, 1, 1) + timedelta(seconds=segundo), servico, origem, conta, resultado


class Testes(unittest.TestCase):
    def test_janela_inclusiva(self):
        base = [evento(i) for i in range(3)]
        self.assertEqual(len(analisar(base + [evento(300)])), 1)
        self.assertEqual(analisar(base + [evento(301)]), [])

    def test_separacao(self):
        self.assertEqual(analisar([evento(i) for i in range(3)] +
                                  [evento(4, origem="outra"), evento(5, servico="SMB")]), [])

    def test_varias_contas(self):
        alertas = analisar([evento(i, str(i)) for i in range(5)])
        self.assertEqual(len(alertas), 1)
        self.assertIn("spraying", alertas[0])

    def test_sucesso_de_outra_conta(self):
        self.assertEqual(len(analisar([evento(i) for i in range(5)] +
                                      [evento(6, "b", resultado="sucesso")])), 1)

    def test_rearme(self):
        self.assertEqual(len(analisar([evento(i) for i in (604,603,602,601,4,3,2,1)])), 2)

    def test_relatorio(self):
        pasta = Path(__file__).parent
        self.assertEqual(relatorio(pasta / "eventos.csv"),
                         (pasta / "resultado.txt").read_text(encoding="utf-8").strip())
