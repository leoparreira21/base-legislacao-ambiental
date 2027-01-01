"""Regressão de identidade e vigência da IN Ibama 22/2021 (RAPP)."""
import csv
import json
import re
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / 'scripts'))
from consultar import texto_atual  # noqa: E402

MAE = 'instrucao-normativa-ibama-22-2021'
ALT25 = 'instrucao-normativa-ibama-1-2025'
ALT23 = 'instrucao-normativa-ibama-27-2023'
RET = 'instrucao-normativa-ibama-22-2020-retificacao-20210922'


def ler(slug):
    return (RAIZ / 'normas' / (slug + '.md')).read_text(encoding='utf-8')


def campo(md, nome):
    return re.search(rf'^{nome}: (.*)$', md, re.M).group(1)


def linha(md, id_):
    return next(l for l in md.splitlines() if '{#' + id_ + '}' in l)


class TestRapp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.mae, cls.alt23, cls.alt25 = map(ler, (MAE, ALT23, ALT25))
        cls.html = (RAIZ / 'html' / f'{MAE}.html').read_text(encoding='utf-8')
        with (RAIZ / 'fila/fila.csv').open(encoding='utf-8-sig', newline='') as f:
            cls.fila = list(csv.DictReader(f, delimiter=';'))

    def test_identidade_fila(self):
        for slug in (MAE, ALT23, RET):
            self.assertEqual(sum(r['id'] == slug for r in self.fila), 1)
        mae = next(r for r in self.fila if r['id'] == MAE)
        self.assertEqual(mae['situacao'], 'convertida')
        self.assertIn('22 de dezembro de 2021', mae['norma'])
        ret = next(r for r in self.fila if r['id'] == RET)
        self.assertIn('RETIFICAÇÃO 02', ret['norma'])
        self.assertIn('22/09/2021', ret['link'])
        self.assertEqual(ret['situacao'], 'pendente')
        self.assertEqual(ret['categoria'], 'efeito-concreto')
        self.assertIn('instrucao-normativa-ibama-22-2020', {r['id'] for r in self.fila})

    def test_vigencia_e_recíprocas(self):
        self.assertEqual(campo(self.mae, 'situacao'), 'vigente')
        self.assertEqual(campo(self.mae, 'revogado_por'), '[]')
        for slug, alt in [(ALT23, self.alt23), (ALT25, self.alt25)]:
            self.assertIn(f'[[{slug}]]', campo(self.mae, 'alterado_por'))
            self.assertIn(f'[[{MAE}]]', campo(alt, 'altera'))
            self.assertEqual(campo(alt, 'revoga'), '[]')
        self.assertEqual(len(re.findall(r'^- \*\*Art\. 21, caput, inciso', self.mae, re.M)), 8)
        self.assertIn(f'[[{MAE}]]', campo(ler('lei-federal-6938-1981'), 'regulamentado_por'))

    def test_anexos_alfabeticos_nao_colidem_com_romanos(self):
        ids = re.findall(r'\{#([\w-]+)\}', self.mae)
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(re.findall(r'^### ANEXO ', self.mae, re.M)), 53)
        for n in range(1, 54):
            self.assertIn(f'anexo{n}', ids)
            self.assertIn(f'id="anexo{n}"', self.html)
        self.assertIn('ANEXO I ', linha(self.mae, 'anexo1'))
        self.assertIn('ANEXO I ', linha(self.mae, 'anexo36'))
        self.assertNotEqual(linha(self.mae, 'anexo1'), linha(self.mae, 'anexo36'))

    def test_quatro_anexos_revogados(self):
        for n in (45, 48, 49, 50):
            dispositivo = f'anexo{n}_lin1'
            l = linha(self.mae, dispositivo)
            self.assertIn('#revogado', l)
            self.assertNotIn(dispositivo, texto_atual(l))
            self.assertRegex(self.html, rf'id="{dispositivo}"[^>]*class="[^"]*revogado|class="[^"]*revogado[^"]*"[^>]*id="{dispositivo}"')
        self.assertEqual(len(re.findall(r'^.*#revogado .*$', self.mae, re.M)), 4)
        self.assertIn(f'[[{MAE}#anexo48|ANEXO U]]', linha(self.alt25, 'art5_cpt'))
        self.assertIn(f'[[{ALT25}#art5_cpt|', linha(self.mae, 'anexo48_lin1'))

    def test_remissao_residual_nao_e_obrigacao_vigente(self):
        for n, cod in [(4, '20 – 60'), (5, '20 – 61')]:
            l = linha(self.mae, f'anexo25_tab1_lin{n}')
            self.assertIn(cod, l)
            self.assertIn('~~Silvicultura ([[#anexo48|Anexo U]])~~', l)
            atual = texto_atual(l)
            self.assertIn('Anexo F', atual)
            self.assertNotIn('Anexo U', atual)
            self.assertNotIn('anexo48', atual)
        self.assertIn('art. 35, §§ 1º, 3º', linha(self.mae, 'anexo25_tab1_lin4'))
        self.assertIn('art. 35, § 1º', linha(self.mae, 'anexo25_tab1_lin5'))
        self.assertRegex(self.html, r'<del>Silvicultura \(<a href="#anexo48">Anexo U</a>\)</del>')

    def test_prazo_e_formulario_vigente(self):
        self.assertIn('1º de fevereiro', linha(self.mae, 'art10_cpt'))
        self.assertIn('31 de março', linha(self.mae, 'art10_cpt'))
        self.assertIn('serão obrigadas', linha(self.mae, 'art9_cpt'))
        self.assertIn('Cadastro Técnico Federal', linha(self.mae, 'art9_par1'))
        self.assertIn('TRANSPORTE DE CARGAS PERIGOSAS', self.mae.split('### ANEXO N {#anexo41}')[1].split('### ANEXO O')[0])
        self.assertIn('4. Categoria', linha(self.mae, 'anexo52_lin7'))
        for n in ('41', '51', '52', '53'):
            self.assertIn(f'[[{MAE}#anexo{n}|', self.alt25)

    def test_ambito_e_nota_verde(self):
        ambitos = json.loads((RAIZ/'consultas/ambitos.json').read_text())['ambitos']
        notas = json.loads((RAIZ/'consultas/notas-verdes.json').read_text())
        with (RAIZ/'consultas/uso-normas.csv').open(encoding='utf-8-sig', newline='') as f:
            usos = {r['slug']: r for r in csv.DictReader(f, delimiter=';')}
        self.assertEqual(usos[MAE]['uso'], 'ambos')
        self.assertEqual(usos[MAE]['ambito'].split(' | '), ambitos[MAE])
        self.assertEqual(usos[ALT23]['ambito'].split(' | '), ambitos[ALT23])
        self.assertIn(MAE, notas)
        self.assertIn(ALT23, notas)


if __name__ == '__main__':
    unittest.main()
