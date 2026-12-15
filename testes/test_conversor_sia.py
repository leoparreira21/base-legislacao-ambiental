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
