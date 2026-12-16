"""Termo de referência do Anexo 1 da Portaria IAT 241/2021."""

import re

from lote_sema import sia

FONTE_PFNM = 'https://dioe.pr.gov.br/portal/edicoes/download/11985/43'
TITULO = 'Termo de Referência para o Projeto Agroflorestal de Manejo e Coleta de PFNM'
NOTA_TRANSCRICAO_PFNM = (
    'O Anexo 1 tem 22 itens, conferidos na página 43 da edição nº 10987 do Diário Oficial. '
    'A versão publicada confirma a remissão a “§4º deste artigo” no item 14. '
    'O anexo está organizado em itens, e o item 13 trata dos carreadores.'
)

RESUMO = f"""O termo orienta o projeto de manejo agroflorestal e coleta de produtos florestais não madeireiros (PFNM), como frutos, cipós, folhas e sementes. O art. 3º da portaria trata do manejo sustentável para fins comerciais por LAC, em remanescentes florestais dentro ou fora de Reserva Legal. O art. 6º lista os documentos que acompanham o projeto. [[lei-federal-12651-2012#art21|Lei Federal nº 12.651/2012, arts. 21 a 24]] e [[portaria-iat-241-2021#art3|Portaria IAT 241/2021, art. 3º]].

- **Proponentes e área.** Identificar as pessoas envolvidas, a carta de compromisso, os imóveis, a área das práticas e a localização conforme o art. 6º.
- **Diagnóstico e retirada.** Informar distribuição geográfica, estado de conservação e ameaças. Descrever a formação florestal, o estágio de desenvolvimento da vegetação e a fragmentação. Estimar o estoque existente, o que permanecerá e o volume explorável por hectare e no total, com cronograma de retirada.
- **Práticas e monitoramento.** Explicar como o manejo conservará as populações, a vegetação, o solo e a água. Estimar a regeneração natural com dados técnicos ou conhecimento tradicional. Indicar períodos de coleta e de descanso protetivo e definir o acompanhamento do ecossistema e das populações. Se houver carreadores para o escoamento da produção, observar a cobertura vegetal e a comunicação da extensão e largura das vias quando houver necessidade de corte.
- **Execução e encerramento.** Informar beneficiamento, destinação, certificação participativa ou controle social quando aplicável e cronograma. Apresentar relatório com conclusões técnicas e científicas sobre as metodologias e a sustentabilidade até seis meses após o término do monitoramento.

Fonte: [Diário Oficial do Paraná nº 10987, Anexo 1, p. 43]({FONTE_PFNM}).
"""


def anexo_pfnm(item, linhas):
    """Separa o termo de referência conferido na publicação do ato."""
    inicio = linhas.index('ANEXO 1')
    titulo = linhas[inicio + 1]
    assert titulo == TITULO.upper(), titulo
    itens = []
    for n, linha in enumerate(linhas[inicio + 2:], 1):
        parte = re.fullmatch(rf'{n}\.\s+(.+)', linha)
        assert parte, linha
        itens.append(f'- **Anexo 1, item {n}** {{#anexo1_lin{n}}} {parte[1]}')
    assert len(itens) == 22

    norma = item['arquivo']
    slug = f'{norma}-anexo1'
    secao = f'### ANEXO 1 — {TITULO} {{#anexo1}}\n\n[[{slug}|Texto e síntese]]\n\n'
    texto = (
        '---\nanexo: ANEXO 1\n'
        f'norma_mae: "[[{norma}]]"\narquivo: {slug}\n'
        'tipo_anexo: termo-referencia\n'
        f'estudo: {sia.yq("Projeto Agroflorestal de Manejo e Coleta de PFNM")}\n'
        'atividades: [manejo-florestal, produto-florestal-nao-madeireiro]\n'
        'modalidades: [lac, autorizacao-ambiental]\n'
        'tags: [estudo-ambiental, manejo-florestal, produto-florestal-nao-madeireiro]\n'
        f'fonte: {sia.yq(FONTE_PFNM)}\n---\n\n'
        f'# ANEXO 1 — {TITULO}\n\n## Texto do anexo\n\n'
        + '\n'.join(itens)
        + f'\n\n## Síntese do conversor (não é texto normativo)\n\n{RESUMO}'
    )
    return secao, {slug: texto}
