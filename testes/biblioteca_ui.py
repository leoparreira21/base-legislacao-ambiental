"""Regressão da biblioteca com HTML real e API simulada, sem acessar D1 ou IA.

python scripts/montar_biblioteca.py _biblioteca
python testes/biblioteca_ui.py
Requer o pacote Python playwright e Chromium (CHROMIUM_EXECUTABLE opcional).
"""
import json
import os
import re
import threading
import unittest
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import sync_playwright, expect

RAIZ = Path(__file__).resolve().parent.parent
SLUG = 'instrucao-normativa-iat-28-2026'
IDS = ['art19_cpt_inc6_alii', 'art34_cpt_inc6_alii', 'art42_cpt_inc9_alii', 'art46_cpt_inc9_alii']
TEXTO = 'sistema de tratamento de efluentes líquidos;'


def dispositivo(slug, id_html, rotulo, texto=TEXTO):
    return dict(legislacao_slug=slug, legislacao_nome=slug, legislacao_ementa='Súmula da API.',
                dispositivo_id_html=id_html, dispositivo_rotulo=rotulo, dispositivo_texto=texto,
                dispositivo_tipo='alinea', dispositivo_revogado=0, dispositivo_estrutura='Seção II')


ITENS = [dispositivo(SLUG, id_html, f'Art. {art}, caput, inciso {inciso}, alínea "i"')
         for id_html, art, inciso in zip(IDS, [19, 34, 42, 46], ['VI', 'VI', 'IX', 'IX'])]
CF = dispositivo('constituicao-federal-1988', 'art156-a_par6_inc6', 'Art. 156-A, § 6º, inciso VI', 'serviços de transporte coletivo')


class Servidor(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


class BibliotecaUI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = ThreadingHTTPServer(('127.0.0.1', 0), partial(Servidor, directory=str(RAIZ / '_biblioteca')))
        cls.thread = threading.Thread(target=cls.servidor.serve_forever, daemon=True)
        cls.thread.start()
        cls.url = f'http://127.0.0.1:{cls.servidor.server_port}'
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE', '/usr/bin/chromium'), args=['--no-sandbox'])

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.servidor.shutdown()
        cls.servidor.server_close()

    def setUp(self):
        self.page = self.browser.new_page(viewport={'width': 1440, 'height': 1000})
        self.page.set_default_timeout(8000)
        self.erros = []
        self.page.on('pageerror', lambda e: self.erros.append(str(e)))
        self.falhar_lista = False
        self.itens = ITENS
        self.reter = False
        self.atrasadas = []
        self.pedidos = []
        self.calibracoes = []
        self.page.route('**/api', lambda r: r.fulfill(json={'endpoints': {'buscar': 'Busca'}}))
        self.page.route('**/api/**', self.api)

    def tearDown(self):
        self.page.close()
        self.assertEqual(self.erros, [])

    def api(self, route):
        if urlparse(route.request.url).path == '/api/especificar':
            q = parse_qs(urlparse(route.request.url).query)['q'][0]
            self.pedidos.append({'especificar': [q]})
            opcoes = ['parcelamento do solo', 'parcelamento de imovel rural', 'loteamento'] if q == 'parcelamento' else []
            route.fulfill(json={'pergunta': q, 'opcoes': opcoes})
            return
        if urlparse(route.request.url).path == '/api/calibrar-termos':
            p = parse_qs(urlparse(route.request.url).query)
            if p.get('token') != ['tok']:
                route.fulfill(status=404, body='Não encontrado')
            elif route.request.method == 'POST':
                self.calibracoes.append(json.loads(route.request.post_data))
                route.fulfill(json={'gravadas': 1})
            else:
                route.fulfill(json={'pergunta': p['q'][0], 'media': 0.35, 'desvio': 0.08, 'termos': [
                    {'termo': 'efluente industrial', 'nota': 0.71, 'faixa': 'alta'},
                    {'termo': 'esgoto sanitario', 'nota': 0.5, 'faixa': 'media'},
                    {'termo': 'silo', 'nota': 0.38, 'faixa': 'baixa'}]})
            return
        if urlparse(route.request.url).path == '/api/filtros':
            route.fulfill(json={'tipos': [{'valor': 'IN IAT', 'total': 66}, {'valor': 'Lei', 'total': 363}],
                                'esferas': [{'valor': 'estadual', 'total': 160}, {'valor': 'federal', 'total': 692}],
                                'anos': [{'valor': 2026, 'total': 35}, {'valor': 2025, 'total': 60}]})
            return
        p = parse_qs(urlparse(route.request.url).query)
        self.pedidos.append(p)
        q = p.get('q', [''])[0]
        itens = [CF] if q == 'transporte' else self.itens if q == 'efluentes' else []
        if self.reter and 'tipo' not in p and 'slug' not in p:
            self.atrasadas.append(route)
            return
        if p.get('tipo') == ['caput']:
            itens = []
        if p.get('modo') == ['sentido']:
            disps = [{**i, 'nota': 0.7, 'link': f"{i['legislacao_slug']}.html#{i['dispositivo_id_html']}"} for i in itens]
            normas = [{'legislacao_slug': itens[0]['legislacao_slug'], 'legislacao_nome': itens[0]['legislacao_nome'],
                       'legislacao_ementa': 'Súmula da API.', 'nota': 0.51, 'nota_unificada': 0.99, 'peso_tags': 9, 'tags_citadas': {'efluente': 9}, 'link': f"{itens[0]['legislacao_slug']}.html",
                       'ambito_citado': ['posto de combustivel'],
                       'por_palavra': {'posicao': 1, 'ocorrencias': 4, 'na_sumula': True},
                       'total_dispositivos': len(disps), 'dispositivos': disps[:3]}] if itens else []
            gerais = [{**CF, 'nota': 0.671, 'link': f"{CF['legislacao_slug']}.html#{CF['dispositivo_id_html']}"}] if itens else []
            route.fulfill(json={'modo': 'sentido', 'nota_minima': 0.65, 'nota_minima_norma': 0.65,
                                'total': len(normas) + len(gerais), 'normas': normas, 'dispositivos_gerais': gerais,
                                'sugestoes_pesquisa': ['efluentes'] if itens else []})
            return
        if q == 'falha':
            route.fulfill(status=500, json={'erro': 'Falha de teste.'})
        elif 'slug' in p:
            if self.falhar_lista:
                route.fulfill(status=503, json={'erro': 'Consulta temporariamente indisponível.'})
            else:
                # Duas páginas para conferir que lista e localizador usam todos os
                # resultados, inclusive além do primeiro lote retornado pela API.
                offset = int(p.get('offset', ['0'])[0])
                route.fulfill(json={'resultados': itens[offset:offset + 2], 'proximo_offset': offset + 2 if len(itens) > offset + 2 else None})
        else:
            route.fulfill(json={'normas': [{**itens[0], 'ocorrencias': len(itens)}] if itens else []})

    def buscar(self, q='efluentes', mobile=False, url=None):
        if mobile:
            self.page.set_viewport_size({'width': 390, 'height': 844})
        self.page.goto(url or self.url, wait_until='networkidle')
        if mobile:
            self.page.get_by_role('button', name='Consulta no texto dos dispositivos').click()
        self.painel = self.page.get_by_role('complementary', name='Consulta no texto')
        # resultados: na área central (tela larga, sem norma aberta) ou abaixo da caixa
        self.res = self.page.get_by_role('region', name='Resultados da consulta')
        self.painel.get_by_role('textbox').fill(q)
        self.painel.get_by_role('button', name='Buscar', exact=True).click()

    def abrir(self):
        self.res.locator('li > button').first.click()
        self.localizador = self.page.get_by_role('region', name='Localizar ocorrências')
        expect(self.localizador.get_by_role('status')).to_have_text('1 de 4')
        self.frame = self.page.frame_locator('iframe')
        expect(self.frame.locator('.ocorrencia-consulta')).to_have_count(4)

    def test_leitor_destaca_so_o_termo(self):
        self.buscar()
        self.abrir()
        marcas = self.frame.locator('mark.termo-consulta')
        expect(marcas).to_have_count(4)
        expect(marcas.first).to_have_text('efluentes')
        # nem o dispositivo encontrado nem o da âncora (.alvo) ganham fundo
        for id_html in IDS:
            for alvo in (f'#{id_html}', f'#{id_html} > summary', f'#{id_html} .texto'):
                fundo = self.frame.locator(alvo).evaluate('(el) => getComputedStyle(el).backgroundColor')
                self.assertIn(fundo, ('rgba(0, 0, 0, 0)', 'transparent'), alvo)
        self.frame.locator('body').press('Escape')
        expect(marcas).to_have_count(0)
        expect(self.frame.locator('#' + IDS[0] + ' .texto')).to_have_text(TEXTO)

    def test_sumula_lista_e_rotulos(self):
        self.buscar()
        cartao = self.res.locator('li').first
        sumula = self.page.evaluate('(slug) => window.CATALOGO_NORMAS.find(n => n.arquivo === slug).ementa', SLUG)
        expect(cartao).to_contain_text(sumula)
        expect(cartao).not_to_contain_text(TEXTO)
        expect(cartao).not_to_contain_text('Art. 19')
        cartao.get_by_role('button', name='Ver os 4 dispositivos').click()
        expect(cartao).to_contain_text(TEXTO)
        rotulo = cartao.locator('ul button').first
        expect(rotulo).to_contain_text('Art. 19, VI, i')
        expect(rotulo.locator('i')).to_have_text('i')
        expect(cartao.locator('ul')).not_to_contain_text('caput')
        expect(cartao.locator('ul')).not_to_contain_text('inciso')
        expect(cartao.locator('ul')).not_to_contain_text('alínea')

    def test_paragrafo_e_ocorrencia_unica(self):
        self.buscar('transporte')
        self.res.get_by_role('button', name='Ver o dispositivo', exact=True).click()
        expect(self.res.locator('ul ul button')).to_contain_text('Art. 156-A, § 6º, VI')

    def test_exemplo_alinea_em_italico(self):
        self.itens = [{**ITENS[0], 'dispositivo_rotulo': 'Art. 8º, caput, inciso VII, alínea "h"'}]
        self.buscar()
        self.res.get_by_role('button', name='Ver o dispositivo', exact=True).click()
        rotulo = self.res.locator('ul ul button .text-primary')
        expect(rotulo).to_have_text('Art. 8º, VII, h')
        expect(rotulo.locator('i')).to_have_text('h')

    def test_localizador_ordem_ciclo_teclado_e_reabertura(self):
        self.buscar()
        self.abrir()
        expect(self.frame.locator('#art19_cpt_inc1')).not_to_have_attribute('open', '')
        self.frame.locator('body').evaluate('(el) => el.dataset.teste = "mesmo-documento"')
        self.localizador.get_by_role('button', name='Próxima ocorrência', exact=True).click()
        expect(self.localizador.get_by_role('status')).to_have_text('2 de 4')
        expect(self.frame.locator('#' + IDS[1])).to_have_class(re.compile(r'\bocorrencia-consulta-atual\b'))
        self.localizador.get_by_role('button', name='Ocorrência anterior', exact=True).click()
        self.localizador.get_by_role('button', name='Ocorrência anterior', exact=True).click()
        expect(self.localizador.get_by_role('status')).to_have_text('4 de 4')
        self.frame.locator('body').press('F3')
        expect(self.localizador.get_by_role('status')).to_have_text('1 de 4')
        self.frame.locator('body').press('Shift+F3')
        expect(self.localizador.get_by_role('status')).to_have_text('4 de 4')
        expect(self.frame.locator('body')).to_have_attribute('data-teste', 'mesmo-documento')
        self.frame.locator('body').press('Escape')
        expect(self.localizador).to_have_count(0)
        expect(self.frame.locator('.ocorrencia-consulta')).to_have_count(0)
        botao = self.page.get_by_role('button', name='Localizar ocorrências', exact=True)
        expect(botao).to_be_focused()
        botao.click()
        expect(self.page.get_by_role('region', name='Localizar ocorrências').get_by_role('status')).to_have_text('4 de 4')

    def test_mobile_e_falha_recuperavel(self):
        self.buscar(mobile=True)
        self.falhar_lista = True
        self.res.locator('li > button').first.click()
        localizador = self.page.get_by_role('region', name='Localizar ocorrências')
        expect(localizador.get_by_role('alert')).to_contain_text('temporariamente indisponível')
        self.falhar_lista = False
        localizador.get_by_role('button', name='Tentar novamente').click()
        expect(localizador.get_by_role('status')).to_have_text('1 de 4')
        self.assertFalse(self.page.evaluate('document.documentElement.scrollWidth > innerWidth'))
        localizador.get_by_role('button', name='Próxima ocorrência', exact=True).click()
        expect(localizador.get_by_role('status')).to_have_text('2 de 4')

    def test_filtros_limpeza_vazio_e_erro(self):
        self.buscar()
        self.abrir()
        self.painel.get_by_role('combobox', name='Tipo de dispositivo').select_option('caput')
        expect(self.res).to_contain_text('Nenhuma norma')
        expect(self.localizador).to_have_count(0)
        self.painel.get_by_role('button', name='Limpar consulta no texto').click()
        expect(self.painel.get_by_role('textbox')).to_have_value('')
        expect(self.painel.get_by_role('textbox')).to_be_focused()
        self.painel.get_by_role('textbox').fill('falha')
        self.painel.get_by_role('button', name='Buscar', exact=True).click()
        expect(self.painel).to_contain_text('Falha de teste.')

    def test_resposta_atrasada_nao_sobrepoe_filtro(self):
        self.reter = True
        self.buscar()
        self.page.wait_for_timeout(100)
        self.assertEqual(len(self.atrasadas), 1)
        self.painel.get_by_role('combobox', name='Tipo de dispositivo').select_option('caput')
        # Mesmo antes da primeira resposta, mudar o filtro cancela a busca pendente.
        expect(self.res).to_contain_text('Nenhuma norma')
        self.atrasadas[0].fulfill(json={'normas': [{**ITENS[0], 'ocorrencias': 4}]})
        self.page.wait_for_timeout(100)
        expect(self.res.locator('li')).to_have_count(0)

    def test_modo_avancado_e_filtros_de_norma(self):
        self.buscar()
        expect(self.res.locator('li').first).to_be_visible()
        self.assertEqual(self.pedidos[-1]['modo'], ['simples'])
        self.assertEqual(self.pedidos[-1]['ocultar_revogados'], ['true'])
        self.painel.get_by_role('button', name='Avançada', exact=True).click()
        expect(self.painel.get_by_role('button', name='Avançada', exact=True)).to_have_attribute('aria-pressed', 'true')
        self.painel.get_by_role('combobox', name='Tipo de norma').select_option('IN IAT')
        self.painel.get_by_role('combobox', name='Esfera').select_option('estadual')
        self.painel.get_by_role('combobox', name='Ano').select_option('2026')
        expect(self.painel.get_by_role('combobox', name='Tipo de norma')).to_contain_text('IN IAT (66)')
        self.page.wait_for_timeout(300)
        ultimo = self.pedidos[-1]
        self.assertEqual((ultimo['modo'], ultimo['tipo_norma'], ultimo['esfera'], ultimo['ano']),
                         (['avancado'], ['IN IAT'], ['estadual'], ['2026']))
        # a lista da norma e o localizador usam os mesmos filtros
        self.res.get_by_role('button', name='Ver os 4 dispositivos').click()
        expect(self.res).to_contain_text(TEXTO)
        self.assertEqual(self.pedidos[-1]['tipo_norma'], ['IN IAT'])
        self.painel.get_by_role('button', name='Limpar filtros').click()
        expect(self.painel.get_by_role('combobox', name='Ano')).to_have_value('')

    def test_resultados_no_centro_e_caixa_fixa_na_direita(self):
        centro = self.page.get_by_role('main')
        largura = lambda: self.painel.bounding_box()['width']
        # antes da busca: o centro mostra o texto do leitor
        self.page.goto(self.url, wait_until='networkidle')
        expect(self.page.get_by_text('Escolha uma norma na lista para ler o texto aqui.')).to_be_visible()
        self.buscar()
        # sem norma aberta: só os resultados vão para o centro; a caixa fica na coluna da direita
        expect(centro.get_by_role('region', name='Resultados da consulta')).to_be_visible()
        expect(centro.get_by_role('button', name='Ver os 4 dispositivos')).to_be_visible()
        expect(self.painel.get_by_role('region', name='Resultados da consulta')).to_have_count(0)
        expect(self.painel.get_by_role('textbox')).to_be_visible()
        expect(self.painel).to_contain_text('Os resultados estão na área central')
        self.assertLessEqual(largura(), 400)
        expect(self.page.get_by_text('Escolha uma norma na lista para ler o texto aqui.')).to_be_hidden()
        # norma aberta (pela consulta): os resultados passam para a coluna, abaixo da caixa
        self.abrir()
        expect(self.painel.get_by_role('region', name='Resultados da consulta')).to_be_visible()
        expect(self.painel.get_by_role('button', name='Ver os 4 dispositivos')).to_be_visible()
        self.assertLessEqual(largura(), 400)
        # norma fechada: os resultados voltam ao centro, com a mesma consulta
        self.page.get_by_role('button', name='Fechar documento').click()
        expect(self.page.locator('iframe')).to_have_count(0)
        expect(centro.get_by_role('button', name='Ver os 4 dispositivos')).to_be_visible()
        expect(self.painel.get_by_role('textbox')).to_have_value('efluentes')
        # norma aberta pela lista da esquerda: o mesmo
        self.page.get_by_role('navigation', name='Normas').get_by_role('link').first.click()
        expect(self.page.locator('iframe')).to_have_count(1)
        expect(self.painel.get_by_role('button', name='Ver os 4 dispositivos')).to_be_visible()

    def test_modo_sentido_mostra_sugestoes_separadas(self):
        self.buscar()
        expect(self.res.locator('li').first).to_be_visible()
        self.painel.get_by_role('button', name='Por sentido', exact=True).click()
        sugestoes = self.res.get_by_role('region', name='Sugestões por sentido')
        expect(sugestoes).to_contain_text('Sugestões por sentido · 2')
        expect(sugestoes).to_contain_text('nota 0.99')  # nota unificada
        expect(sugestoes).not_to_contain_text('nota 0.51')
        expect(sugestoes).not_to_contain_text('peso')
        expect(self.painel).to_contain_text('Na busca por sentido, a busca leva para termos de busca. Selecione para refinar a sua busca.')
        expect(sugestoes).to_contain_text('âmbito: posto de combustivel')
        expect(sugestoes).to_contain_text('palavra: 4 dispositivos')  # também achada pela busca por palavra
        expect(sugestoes).to_contain_text('termos na súmula')  # súmula pesa mais
        # dispositivo de norma geral, em bloco próprio
        gerais = sugestoes.get_by_role('region', name='Dispositivos em normas gerais')
        expect(gerais).to_contain_text('Dispositivos em normas gerais · 1')
        expect(gerais).to_contain_text('0.67')
        expect(sugestoes).to_contain_text('e mais 1 dispositivo com sentido parecido')  # 4 dispositivos, 3 mostrados
        self.assertEqual(self.pedidos[-1]['modo'], ['sentido'])
        self.assertNotIn('agrupar', self.pedidos[-1])
        # a lista por norma da consulta simples não aparece junto
        expect(self.res.get_by_role('button', name='Ver os 4 dispositivos')).to_have_count(0)
        sugestoes.locator('li > button').first.click()  # a norma
        expect(self.page.locator('iframe')).to_have_attribute('title', re.compile(r'28/2026'))
        dispositivo = sugestoes.locator('li li > button').first  # o dispositivo, abaixo dela
        dispositivo.click()
        expect(dispositivo).to_have_class(re.compile(r'\bbg-accent\b'))  # aberto nesse dispositivo
        # sugestão de pesquisa (termo relacionado): fora do resultado; o clique faz a nova busca
        termos = sugestoes.locator('[aria-label="Pesquisar também"]')
        expect(termos).to_contain_text('Pesquisar também:')
        termos.get_by_role('button', name='efluentes').click()
        expect(self.painel.get_by_role('textbox')).to_have_value('efluentes')
        self.assertEqual(self.pedidos[-1]['q'], ['efluentes'])
        self.painel.get_by_role('textbox').fill('assunto sem norma')
        self.painel.get_by_role('button', name='Buscar', exact=True).click()
        expect(sugestoes).to_contain_text('Nenhuma sugestão passou da nota mínima')


    def test_sentido_pede_especificacao_antes_de_buscar(self):
        self.buscar()
        expect(self.res.locator('li').first).to_be_visible()
        self.painel.get_by_role('button', name='Por sentido', exact=True).click()
        expect(self.res.get_by_role('region', name='Sugestões por sentido')).to_be_visible()  # "efluentes": nada a especificar
        self.painel.get_by_role('textbox').fill('parcelamento')
        self.painel.get_by_role('button', name='Buscar', exact=True).click()
        esp = self.res.get_by_role('region', name='Especifique')
        expect(esp).to_contain_text('Especifique:')
        expect(esp.get_by_role('button', name='parcelamento de imovel rural')).to_be_visible()
        self.assertFalse(any(p.get('modo') == ['sentido'] and p.get('q') == ['parcelamento'] for p in self.pedidos))  # ainda não buscou
        esp.get_by_role('button', name='parcelamento do solo').click()
        expect(self.res.get_by_role('region', name='Sugestões por sentido')).to_be_visible()
        self.assertEqual((self.pedidos[-1]['q'], self.pedidos[-1]['modo']), (['parcelamento do solo'], ['sentido']))
        self.assertNotIn({'especificar': ['parcelamento do solo']}, self.pedidos)  # termo escolhido: busca direto
        expect(self.painel.get_by_role('textbox')).to_have_value('parcelamento do solo')
        # "como digitado" também busca direto
        self.painel.get_by_role('textbox').fill('parcelamento')
        self.painel.get_by_role('button', name='Buscar', exact=True).click()
        self.res.get_by_role('region', name='Especifique').get_by_role('button', name='Buscar “parcelamento” como digitado').click()
        expect(self.res.get_by_role('region', name='Sugestões por sentido')).to_be_visible()
        self.assertEqual(self.pedidos[-1]['q'], ['parcelamento'])

    def test_calibrar_termos_so_com_token(self):
        self.buscar()
        expect(self.res.locator('li').first).to_be_visible()
        expect(self.res.get_by_role('region', name='Calibrar termos')).to_have_count(0)  # sem token, nada
        self.buscar(url=self.url + '/?calibrar=tok')
        painel = self.res.get_by_role('region', name='Calibrar termos')
        expect(painel).to_contain_text('efluente industrial')
        linha = painel.locator('li').filter(has_text='efluente industrial')
        linha.get_by_role('button', name='Parecido').click()
        painel.locator('li').filter(has_text='silo').get_by_role('button', name='Sem relação').click()
        painel.get_by_role('button', name='Enviar (2)').click()
        expect(self.res).to_contain_text('Calibração registrada')
        self.assertEqual(self.calibracoes[-1]['pergunta'], 'efluentes')
        self.assertEqual([(r['termo'], r['relacao']) for r in self.calibracoes[-1]['respostas']],
                         [('efluente industrial', 'parecido'), ('silo', 'sem_relacao')])
        # o token fica no navegador: a próxima busca já mostra o painel
        self.painel.get_by_role('textbox').fill('transporte')
        self.painel.get_by_role('button', name='Buscar', exact=True).click()
        expect(self.res.get_by_role('region', name='Calibrar termos')).to_contain_text('Qual a relação de cada termo com “transporte”?')

    def test_auxiliar_abre_pelo_link_mas_fica_fora_da_lista(self):
        self.page.goto(self.url + '/#resolucao-conama-362-2005')
        leitor = self.page.frame_locator('main iframe')
        leitor.locator('a[href*="resolucao-conama-450-2012.html"]').first.evaluate('(a) => { setTimeout(() => a.click()) }')  # o clique troca o leitor
        expect(self.page.locator('main')).to_contain_text('Norma auxiliar')
        expect(leitor.locator('h1')).to_contain_text('CONAMA nº 450')
        self.assertIn('#resolucao-conama-450-2012', self.page.url)
        expect(self.page.locator('nav a[aria-current="page"]')).to_have_count(0)
        self.page.locator('aside input').first.fill('450/2012')
        expect(self.page.locator('nav a[href*="resolucao-conama-450-2012"]')).to_have_count(0)
        self.page.go_back()
        expect(leitor.locator('h1')).to_contain_text('CONAMA nº 362')

    def test_auxiliar_abre_pelo_endereco(self):
        self.page.goto(self.url + '/#resolucao-conama-450-2012')
        expect(self.page.frame_locator('main iframe').locator('h1')).to_contain_text('CONAMA nº 450')


if __name__ == '__main__':
    unittest.main(verbosity=2)
