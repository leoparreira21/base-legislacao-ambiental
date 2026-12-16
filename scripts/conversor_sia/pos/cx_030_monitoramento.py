"""Diretrizes de monitoramento preventivo e hidrogeologia da Portaria IAT 273/2025."""

from lote_sema import sia

FONTE_MONITORAMENTO = (
    'https://www.iat.pr.gov.br/sites/agua-terra/files/documento/'
    '2025-05/Portaria_273-2025-Anexos.pdf'
)
NOTA_MONITORAMENTO = (
    'Os Anexos I e II da ficha foram conferidos com o PDF oficial do IAT, que tem 11 páginas. '
    'O endereço divulgado na ficha usa a pasta arquivos_restritos; a cópia pública está em '
    f'{FONTE_MONITORAMENTO}. O conteúdo dos anexos coincide após a reunião das quebras de linha '
    'e a retirada dos rodapés repetidos do PDF.'
)

RESUMO_MONITORAMENTO = """O programa serve para detectar alterações na água subterrânea perto das fontes potenciais de contaminação. Aplica-se aos responsáveis pela operação das atividades abrangidas pelo art. 3º da portaria. A execução observa as normas setoriais e eventuais condicionantes da Licença de Operação. A superação de Valor de Investigação exige a identificação da causa e a adoção dos procedimentos do art. 11, § 3º, da Resolução CEMA 129/2023. [[portaria-iat-273-2025#art3|Portaria IAT 273/2025, art. 3º]] e [[resolucao-cema-129-2023#art11_par3|Resolução CEMA 129/2023, art. 11, § 3º]].

- **Planejamento.** Reunir o estudo hidrogeológico, as fontes potenciais de contaminação e as substâncias que serão analisadas. O modelo conceitual organiza as hipóteses de liberação e deslocamento dessas substâncias. Usá-lo para posicionar e dimensionar os poços, incluindo ao menos um poço a montante de todas as fontes potenciais. A montante significa antes da fonte no sentido do fluxo subterrâneo.
- **Relatório do programa.** Documentar empreendimento, poços, perfis, mapas, procedimentos de amostragem, controle de qualidade, periodicidade, Anotações de Responsabilidade Técnica (ART) e valores de comparação. O plano deve prever os Valores de Investigação do Anexo II da Resolução CONAMA 420/2009, suas atualizações ou outros valores de referência estaduais. [[portaria-iat-273-2025#art4|Portaria IAT 273/2025, art. 4º]] e [[resolucao-conama-420-2009|Resolução CONAMA 420/2009, Anexo II]].
- **Relatório de campanha.** Registrar condições de campo, poços, mapa potenciométrico atualizado, chuvas, parâmetros medidos, validade das amostras, série histórica, comparação com padrões, providências e documentação comprobatória. Validade, ou holding time, é o prazo para a análise depois da coleta de acordo com o parâmetro e a preservação aplicável. Os ensaios são feitos por laboratório acreditado e cadastrado no IAT. [[resolucao-cema-100-2017|Resolução CEMA 100/2017]].
"""

RESUMO_HIDROGEOLOGIA = """O estudo subsidia a localização dos poços e a interpretação do monitoramento preventivo. A análise parte das condições regionais, verifica a área em campo e consolida um modelo inicial da infiltração e circulação da água.

- **Escala regional.** Sintetizar bibliografia e dados públicos sobre unidades aquíferas, porosidade, recarga e descarga, águas superficiais, chuva, solos, vulnerabilidade e fluxo subterrâneo. Representar em mapa os dados relevantes para a área estudada.
- **Escala local.** Inspecionar a área e seu entorno, levantar os poços tubulares cadastrados em um raio de 500 metros e registrar as chuvas do mês anterior ao campo. Realizar sondagens de reconhecimento, produzir pelo menos duas seções e delimitar as unidades hidroestratigráficas, ou camadas agrupadas por seu comportamento em relação à circulação de água.
- **Modelo inicial.** Reunir mapas, seções e registros de campo para descrever como a água infiltra e circula. O mapa potenciométrico liga os pontos de mesma carga hidráulica e ajuda a inferir a direção do fluxo. Indicar no mapa a localização das sondagens. [[portaria-iat-273-2025-anexo1|Programa de Monitoramento Preventivo, Anexo I]].
"""

ANEXOS = (
    ('I', 'Programa de Monitoramento Preventivo das Águas Subterrâneas',
     'monitoramento-preventivo', RESUMO_MONITORAMENTO),
    ('II', 'Estudo Hidrogeológico Aplicado ao Monitoramento Preventivo das Águas Subterrâneas',
     'hidrogeologia', RESUMO_HIDROGEOLOGIA),
)


def anexos_monitoramento(item, linhas):
    """Retorna duas seções remissivas e os respectivos documentos de diretrizes."""
    inicio = linhas.index('ANEXO I')
    meio = linhas.index('ANEXO II', inicio + 1)
    textos = linhas[inicio + 1:meio], linhas[meio + 1:]
    assert [len(bloco) for bloco in textos] == [78, 21]
    secoes, documentos = [], {}
    for n, ((numero, estudo, tag, resumo), bloco) in enumerate(zip(ANEXOS, textos, strict=True), 1):
        titulo, *corpo = bloco
        assert titulo.startswith('DIRETRIZES MÍNIMAS')
        slug = f'{item["arquivo"]}-anexo{n}'
        transcricao = '\n'.join(
            f'- **Anexo {numero}, linha {i}** {{#anexo{n}_lin{i}}} {linha}'
            for i, linha in enumerate(corpo, 1)
        )
        secoes.append(f'### ANEXO {numero} — {estudo} {{#anexo{n}}}\n\n[[{slug}|Texto e síntese]]\n\n')
        documentos[slug] = (
            f'---\nanexo: ANEXO {numero}\nnorma_mae: "[[{item["arquivo"]}]]"\narquivo: {slug}\n'
            f'tipo_anexo: diretriz-estudo\nestudo: {sia.yq(estudo)}\n'
            'atividades: [atividade-potencialmente-geradora-de-area-contaminada]\nmodalidades: [lo]\n'
            f'tags: [agua-subterranea, area-contaminada, estudo-ambiental, {tag}]\n'
            f'fonte: {sia.yq(FONTE_MONITORAMENTO)}\n---\n\n'
            f'# ANEXO {numero} — {titulo}\n\n## Texto do anexo\n\n{transcricao}\n\n'
            f'## Síntese do conversor (não é texto normativo)\n\n{resumo}\n'
            f'Fonte: [IAT, Portaria 273/2025, Anexo {numero}]({FONTE_MONITORAMENTO}).\n'
        )
    return ''.join(secoes), documentos
