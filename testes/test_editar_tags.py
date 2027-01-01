import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import excluir_tags as et  # noqa: E402
from auditar_taxonomia_tags import validar_taxonomia  # noqa: E402


def no(i, grupo, pai=None):
    return {'id': i, 'grupo': grupo, 'pai': pai, 'status': 'x', 'anotavel': True}


class EditarTagsTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        r = self.raiz = Path(tmp.name)
        for d in ('normas', 'consultas', 'docs'):
            (r / d).mkdir()
        (r / 'normas/a.md').write_text('---\nnorma: "A"\ntags: [avo, pai, filho, solta]\n---\ncorpo\n', encoding='utf-8')
        self.grava('taxonomia-tags.proposta', {'grupos': ['g1', 'g2', 'controle-editorial'], 'aliases': {}, 'nos': [
            no('avo', 'g1'), no('filho', 'g1', 'pai'), no('pai', 'g1', 'avo')]})
        self.grava('historico-tags', {'excluidas': ['velha'], 'mescladas': {}})
        self.grava('formas-tags', {'amplas': ['pai'], 'formas': {'pai': ['genitor'], 'filho': ['pai']}})
        self.grava('tags-sem-tema', {'natureza_da_citacao': ['pai']})
        c = r / 'consultas'
        for p in (mock.patch.multiple(et, ROOT=r, TAXONOMIA=c / 'taxonomia-tags.proposta.json', HISTORICO=c / 'historico-tags.json',
                                      FORMAS=c / 'formas-tags.json', SEM_TEMA=c / 'tags-sem-tema.json', DADOS=r / 'docs/d.json'),
                  mock.patch.object(et.subprocess, 'run', return_value=SimpleNamespace(stdout='abc'))):
            p.start()
            self.addCleanup(p.stop)

    def grava(self, nome, d):
        (self.raiz / f'consultas/{nome}.json').write_text(json.dumps(d), encoding='utf-8')

    def le(self, nome):
        return json.loads((self.raiz / f'consultas/{nome}.json').read_text(encoding='utf-8'))

    def roda(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as s:
            return et.main(list(args)), s.getvalue()

    def nos(self):
        return {n['id']: (n['grupo'], n['pai']) for n in self.le('taxonomia-tags.proposta')['nos']}

    def test_renomear(self):
        self.assertEqual(self.roda('--aplicar', '--renomear', 'pai', 'mae')[0], 0)
        self.assertIn('tags: [avo, mae, filho, solta]', (self.raiz / 'normas/a.md').read_text(encoding='utf-8'))
        self.assertEqual(self.nos(), {'avo': ('g1', None), 'filho': ('g1', 'mae'), 'mae': ('g1', 'avo')})
        self.assertEqual(self.le('historico-tags')['mescladas'], {'pai': 'mae'})
        # a expressão "pai", que não é a tag, fica
        self.assertEqual(self.le('formas-tags'), {'amplas': ['mae'], 'formas': {'mae': ['genitor'], 'filho': ['pai']}})
        self.assertEqual(self.le('tags-sem-tema'), {'natureza_da_citacao': ['mae']})

    def test_renomear_de_volta_e_para_nome_excluido(self):
        self.roda('--aplicar', '--renomear', 'pai', 'mae')
        self.roda('--aplicar', '--renomear', 'mae', 'pai')
        self.assertEqual(self.le('historico-tags')['mescladas'], {'mae': 'pai'})
        self.assertEqual(self.le('taxonomia-tags.proposta')['aliases'], {'mae': 'pai'})
        self.roda('--aplicar', '--renomear', 'pai', 'velha')
        self.assertEqual(self.le('historico-tags'), {'excluidas': [], 'mescladas': {'mae': 'velha', 'pai': 'velha'}})

    def test_recusas_e_simulacao_nao_gravam(self):
        antes = {p: p.read_bytes() for p in self.raiz.rglob('*') if p.is_file()}
        for args in (['--renomear', 'pai', 'filho'], ['--renomear', 'nada', 'x'], ['--renomear', 'pai', 'Mãe'], ['--renomear', 'pai', 'revogado'],
                     ['--renomear', 'pai'], ['--grupo', 'g9', 'pai'], ['--grupo', 'controle-editorial', 'pai'], ['--grupo', 'g2', 'nada'], ['--grupo', 'g2']):
            self.assertEqual(self.roda('--aplicar', *args)[0], 1, args)
        self.assertEqual(self.roda('--renomear', 'pai', 'mae')[0], 0)
        self.assertEqual(self.roda('--grupo', 'g2', 'pai')[0], 0)
        self.assertEqual(antes, {p: p.read_bytes() for p in self.raiz.rglob('*') if p.is_file()})

    def test_mudar_grupo(self):
        self.assertIn('2 tag(s)', self.roda('--aplicar', '--grupo', 'g2', '#pai', 'solta')[1])
        # o filho, que ficou em g1, passa ao avô; a tag sem nó ganha um
        self.assertEqual(self.nos(), {'avo': ('g1', None), 'filho': ('g1', 'avo'), 'pai': ('g2', None), 'solta': ('g2', None)})
        self.assertEqual(validar_taxonomia(self.le('taxonomia-tags.proposta'), {'avo', 'pai', 'filho', 'solta'}), [])
        dados = json.loads((self.raiz / 'docs/d.json').read_text(encoding='utf-8'))
        self.assertEqual(dados['grupos'], ['g1', 'g2'])

    def test_mudar_grupo_da_familia_mantem_os_pais(self):
        self.roda('--aplicar', '--grupo', 'g2', 'pai', 'filho')
        self.assertEqual(self.nos()['filho'], ('g2', 'pai'))


if __name__ == '__main__':
    unittest.main()
