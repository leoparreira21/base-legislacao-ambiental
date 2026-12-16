"""Cabeçalho das normas: um só título e uma só ementa (README, "Cabeçalho: um só título e uma só ementa")."""
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import uniformizar_cabecalho as u  # noqa: E402
import validar  # noqa: E402

FM = '---\nnorma: "Lei Federal nº 15.022/2024"\nnumero: 15022\nano: 2024\n---\n'
SUJO = (FM + "\n# Lei Federal nº 15.022, de 13 de novembro de 2024 {#lei-federal-15022-2024}\n\n"
        "> **Ementa:** Estabelece o inventário da Lei nº 1 e dá outras providências.\n\n"
        "LEI Nº 15.022, DE 13 DE NOVEMBRO DE 2024\n\n"
        "Estabelece o inventário da [[lei-x|Lei nº 1]] e dá outras providências.\n\n"
        "**O PRESIDENTE DA REPÚBLICA**\n\nFaço saber que o Congresso Nacional decreta e eu sanciono a seguinte Lei:\n\n"
        "###### Art. 1º {#art1}\n\n**Art. 1º, caput** {#art1_cpt} Texto.\n")


class TestCabecalho(unittest.TestCase):
    def test_remove_epigrafe_e_ementa_repetidas(self):
        novo, rel = u.corrigir(SUJO)
        self.assertIsNotNone(rel)
        self.assertNotIn("LEI Nº 15.022, DE 13", novo)
        self.assertEqual(novo.count("Estabelece o inventário"), 1)
        self.assertIn("> **Ementa:** Estabelece o inventário da [[lei-x|Lei nº 1]]", novo)  # fica a do original, com link
        self.assertIn("**O PRESIDENTE DA REPÚBLICA**", novo)
        self.assertIsNone(u.corrigir(novo)[1])  # idempotente

    def test_validador_aponta_o_cabecalho_repetido(self):
        fm = {"numero": 15022}
        corpo = SUJO.split("---\n", 2)[2]
        self.assertEqual(len(validar.cabecalho_repetido(fm, corpo)), 2)
        self.assertEqual(validar.cabecalho_repetido(fm, u.corrigir(SUJO)[0].split("---\n", 2)[2]), [])

    def test_preambulo_com_considerando_nao_e_ementa(self):
        t = (FM + "\n# Resolução X nº 15.022, de 1 de janeiro de 2024 {#x}\n\n> **Ementa:** Dispõe sobre a coisa.\n\n"
             "Considerando a necessidade de dispor sobre a coisa;\n\nRESOLVE:\n\n###### Art. 1º {#art1}\n")
        self.assertIsNone(u.corrigir(t)[1])
        self.assertEqual(validar.cabecalho_repetido({"numero": 15022}, t.split("---\n", 2)[2]), [])


if __name__ == "__main__":
    unittest.main()
