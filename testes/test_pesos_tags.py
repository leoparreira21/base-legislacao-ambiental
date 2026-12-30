"""Pesos das tags por norma (regra de Leo, 30/12/2026): súmula ou nota verde 4, definição 3,
tag comum 2, considerando 1 (só com as tags da súmula de quem cita). Os pesos se somam."""
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / 'scripts'))
import pesos_tags as pt  # noqa: E402


def norma(tags=(), ementa='', nota='', nomes='', corpo='', situacao='vigente'):
    return dict(tags=list(tags), ementa=ementa, nota=nota, nomes=nomes, corpo=corpo, situacao=situacao)


DEF = '**Art. 2º, caput** {#art2_cpt} Para os fins desta Resolução, entende-se por:\n\n- **Art. 2º, caput, inciso I** {#art2_cpt_inc1} Efluente: despejo líquido;\n'


class Pesos(unittest.TestCase):
    def pesos(self, normas, formas=None):
        return pt.calcular(normas, formas or {})

    def test_cada_origem_tem_o_seu_peso(self):
        n = {
            'sumula': norma(ementa='Dispõe sobre o lançamento de efluentes.'),
            'nota': norma(nota='Padrões de lançamento de efluentes'),
            'definicao': norma(corpo=DEF),
            'tag': norma(tags=['efluente']),
        }
        self.assertEqual(self.pesos(n), {'efluente': {'sumula': 4, 'nota': 4, 'definicao': 3, 'tag': 2}})

    def test_pesos_se_somam_quando_ocorrem_juntos(self):
        citada = norma(tags=['efluente'], ementa='Efluentes.', nota='Efluentes', corpo=DEF)
        cita = norma(ementa='Trata de efluentes.', corpo='Considerando a [[citada|Resolução 1]];\n')
        p = self.pesos({'citada': citada, 'cita': cita})
        self.assertEqual(p['efluente'], {'citada': 4 + 3 + 2 + 1, 'cita': 4})  # súmula e nota contam uma vez só

    def test_considerando_passa_so_as_tags_da_sumula_e_nao_em_cadeia(self):
        n = {
            'geral': norma(tags=['fauna']),
            'meio': norma(tags=['outorga'], ementa='Sobre efluentes', corpo='Considerando a [[geral|Lei]];\n'),
            'ponta': norma(tags=['ruido'], ementa='Sobre ruído', corpo='CONSIDERANDO o disposto na [[meio#art1|Res.]];\n\n**Art. 1º** Vale a [[geral|Lei]].\n'),
            'x': norma(tags=['efluente']),
        }
        p = self.pesos(n)
        self.assertEqual(p['efluente'], {'geral': 1, 'meio': 4, 'x': 2})
        self.assertEqual(p['outorga'], {'meio': 2})  # tag comum de quem cita não passa
        self.assertEqual(p['ruido'], {'ponta': 6, 'meio': 1})  # não chega à geral

    def test_formas_da_tag_plural_preposicao_e_sinonimo(self):
        n = {
            'conama-273': norma(tags=['posto-combustivel'], nota='Licenciamento de postos de combustíveis'),
            'conama-382': norma(tags=['emissao-atmosferica'], ementa='Limites de emissão de poluentes atmosféricos'),
            'app': norma(tags=['app'], ementa='Áreas de Preservação Permanente'),
        }
        p = self.pesos(n, {'app': ['area de preservacao permanente']})
        self.assertEqual(p['posto-combustivel'], {'conama-273': 6})
        self.assertEqual(p['emissao-atmosferica'], {'conama-382': 6})
        self.assertEqual(p['app'], {'app': 6})

    def test_definicao_so_do_termo_inteiro(self):
        n = {'a': norma(corpo=DEF.replace('Efluente:', 'Estação de tratamento de efluente:')), 'b': norma(tags=['efluente'])}
        self.assertEqual(self.pesos(n)['efluente'], {'b': 2})

    def test_artigo_seguinte_encerra_as_definicoes(self):
        n = {'a': norma(corpo=DEF.replace('Efluente', 'Lodo') + '**Art. 3º, caput** {#art3_cpt} Efluente: vedado o lançamento;\n'), 'b': norma(tags=['efluente'])}
        self.assertEqual(self.pesos(n)['efluente'], {'b': 2})

    def test_ficam_fora_revogadas_e_tags_sem_tema(self):
        n = {'velha': norma(tags=['efluente'], situacao='revogada'), 'nova': norma(tags=['efluente', 'prazo'])}
        self.assertEqual(self.pesos(n), {'efluente': {'nova': 2}})


class Base(unittest.TestCase):
    def test_formas_so_para_tags_que_existem(self):
        em_uso = {t for n in pt.ler_normas(RAIZ).values() for t in n['tags']}
        self.assertEqual(sorted((set(pt.ler_formas(RAIZ)) | pt.ler_amplas(RAIZ)) - em_uso), [])

    def test_quem_trata_do_assunto_fica_acima_de_quem_so_define(self):
        p = pt.calcular(pt.ler_normas(RAIZ), pt.ler_formas(RAIZ))['area-contaminada']
        self.assertGreater(p['resolucao-conama-420-2009'], p['lei-federal-12305-2010'])


if __name__ == '__main__':
    unittest.main()
