"""Regressões do contrato de fichas, executadas também pelo CI dos PRs.

Este teste avalia estrutura e casos editoriais conhecidos, não a precisão
de um modelo de IA nem a validade jurídica de todas as interpretações.
"""
import json
import re
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validar_aplicabilidade as va


# Executa os autotestes do validador no discovery do CI.
ValidatorTests = va.ValidatorTests


class FichasAplicabilidadeTests(unittest.TestCase):
    def ficha(self, n):
        path = ROOT / "consultas/aplicabilidade" / f"instrucao-normativa-iat-{n}.json"
        return json.loads(path.read_text(encoding="utf-8"))

    def test_todas_fichas_validam(self):
        self.assertEqual([], va.validate_all())

    def test_melhorias_ugl_aa_preserva_quatro_condicoes(self):
        ficha = self.ficha("14-2026")
        apps = [a for a in ficha["aplicacoes"] if a["dispositivos"] == ["art40_cpt"]]
        self.assertEqual(1, len(apps))
        a = apps[0]
        condicoes = ("alteração de porte", "diversificação da atividade",
                     "aumento de potencial poluidor/degradador", "mudança da modalidade")
        for condicao in condicoes:
            self.assertIn(condicao, a["quando"])
        self.assertEqual(4, len(a["depende_de"]))
        self.assertIn("AA específica", a["exige"])
        self.assertIn("não concluir automaticamente", a["exige"])
        self.assertIn("alteração da modalidade de licenciamento", a["trecho"])
        self.assertTrue(any("não se enquadra automaticamente" in x for x in ficha["nao_se_aplica"]))

    def test_500_arvores_isencao_documental_nao_lac(self):
        ficha = self.ficha("14-2025")
        for art in (5, 7):
            apps = [a for a in ficha["aplicacoes"] if f"art{art}_cpt" in a["dispositivos"]
                    and "até 500" in a["quando"]]
            self.assertEqual(1, len(apps))
            a = apps[0]
            for s in ("projeto", "ART", "LAC"):
                self.assertIn(s, a["exige"])
            self.assertIn("continu", a["exige"])
        for limiar in ("500 árvores", "501 árvores"):
            self.assertTrue(any(limiar in x for x in ficha["nao_se_aplica"]))

    def test_cnaes_anexo_unico_preservam_todas_condicoes_da_linha(self):
        ficha = self.ficha("11-2026")
        norma = va.NORMS / "instrucao-normativa-iat-11-2026.md"
        dev, _, _ = va.read_sources(norma)
        linhas = {k: v for k, v in dev.items() if re.fullmatch(r"anexo1_tab1_lin\d+", k)}
        self.assertTrue(linhas)
        citadas = Counter()
        p = re.compile(r"^CNAE: (.*?) \| DESCRITIVO DA ATIVIDADE: (.*?) \| CONDIÇÕES PARA BAIXO RISCO AMBIENTAL: (.*?)$")
        for a in ficha["aplicacoes"]:
            for did in a["dispositivos"]:
                if did not in linhas:
                    continue
                citadas[did] += 1
                m = p.fullmatch(linhas[did])
                self.assertIsNotNone(m, did)
                codigo, nome, condicao = m.groups()
                self.assertIn(codigo + " " + nome, a["quando"], did)
                if condicao == "—":
                    self.assertIn("sem condição específica", a["exige"], did)
                else:
                    self.assertIn(condicao, a["exige"], did)
                self.assertIn("arts. 9º e 10", a["exige"], did)
        self.assertEqual(Counter({k: 1 for k in linhas}), citadas)


if __name__ == "__main__":
    unittest.main()
