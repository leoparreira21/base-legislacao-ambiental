"""Testes sem rede nem alterações no acervo."""
import sys
import unittest
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts/conversor_sia'))
import sia


class TestSia(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.raiz = Path(tmp.name)
        (self.raiz / 'normas').mkdir()
        (self.raiz / 'tags.md').write_text('', encoding='utf-8')
        self.enterContext(patch.multiple(sia, RAIZ=tmp.name, CACHE=tmp.name))
        self.link = 'https://celepar7.pr.gov.br/sia/atosnormativos/form_cons_ato1.asp?Codigo=1'
        self.cache = self.raiz / 'sia-1.html'

    def test_resposta_sem_documento(self):
        with patch('urllib.request.urlopen', return_value=BytesIO(b'<html>Erro</html>')):
            with self.assertRaisesRegex(ValueError, 'Documento'):
                sia.baixar(self.link)
        self.assertFalse(self.cache.exists())

    def test_relatorio_e_fontes(self):
        html = ('<td>Ementa:</td><td>Dispõe sobre...</td>'
                '<td>Documento:</td><td>Art. 1º Ver ANEXO II.</td>')
        item = dict(arquivo='portaria-iap-1-2000', link=self.link, link_pdf=self.link)
        with patch('urllib.request.urlopen', return_value=BytesIO(html.encode('cp1252'))) as baixar:
            sia.baixar(self.link)
            avisos = sia.converter(item)
            baixar.assert_called_once()
        self.assertTrue(any('truncada' in a for a in avisos))
        self.assertTrue(any('cita anexo' in a for a in avisos))
        md = (self.raiz / 'normas/portaria-iap-1-2000.md').read_text(encoding='utf-8')
        self.assertIn('Dispõe sobre...', md)
        self.assertNotIn('publicação no Diário Oficial do Estado:', md)

    def test_portaria_com_lista_de_revogacoes(self):
        html = ('<td>Data:</td><td>01/01/1900</td><td>Documento:</td><td>'
                'PORTARIA IAP Nº 1 DE 02 DE JULHO DE 2010<br>'
                'O Diretor Presidente do IAP<br>• Considerando a necessidade de revisão.<br>'
                'Continuação da Portaria nº 1/2010/IAP/GP fl.02.<br>RESOLVE:<br>'
                'Art. 1º Ficam revogadas as Portarias IAP nos. 046/06, 060/06 e 097/06.<br>'
                'Art. 2º Aplica-se o Anexo 8 da Resolução CEMA/PR 65/2008.</td>')
        self.cache.write_text(html, encoding='utf-8')
        avisos = sia.converter(dict(arquivo='portaria-iap-1-2010', link=self.link))
        md = (self.raiz / 'normas/portaria-iap-1-2010.md').read_text(encoding='utf-8')
        self.assertIn('data_assinatura: 2010-07-02', md)
        self.assertIn('revoga: ["[[portaria-iap-46-2006]]", "[[portaria-iap-60-2006]]", "[[portaria-iap-97-2006]]"]', md)
        self.assertIn('[[resolucao-cema-65-2008|', md)
        self.assertNotIn('Continuação da Portaria', md.split('## Notas de transcrição')[0])
        self.assertFalse(any('cita anexo' in a for a in avisos))

    def test_marcadores(self):
        linhas = ['a. Um;b. Dois;', 'l. Doze;', '§ Único. Texto.']
        self.assertEqual(sia.preparar_corpo(linhas, []),
                         ['a) Um;', 'b) Dois;', 'l) Doze;', 'Parágrafo único - Texto.'])


    def test_indicadores_da_matriz(self):
        html = ('<td>Documento:</td><td>Art. 6º Indicadores:<br>'
                'III.1 Área suprimida<br>0 < As <= 50<br>As > 50</td>')
        corpo = sia.campos(html)['linhas']
        self.assertEqual(sia.preparar_corpo(corpo, []),
                         ['Art. 6º Indicadores:', 'III.1 Área suprimida', '0 < As <= 50', 'As > 50'])
