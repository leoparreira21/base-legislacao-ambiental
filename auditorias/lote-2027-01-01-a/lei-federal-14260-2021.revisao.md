# Revisão – Lei nº 14.260, de 8 de dezembro de 2021

Entrada: Markdown limpo a partir do [texto atualizado da Câmara](https://www2.camara.leg.br/legin/fed/lei/2021/lei-14260-8-dezembro-2021-792071-normaatualizada-pl.pdf), pp. 1–3 com conteúdo normativo e p. 4 com assinaturas. Fontes do cotejo: [DOU 09/12/2021, p. 1](https://pesquisa.in.gov.br/imprensa/servlet/INPDFViewer?captchafield=firstAccess&data=09%2F12%2F2021&jornal=515&pagina=1), [DOU 05/08/2022, p. 2](https://pesquisa.in.gov.br/imprensa/servlet/INPDFViewer?captchafield=firstAccess&data=05%2F08%2F2022&jornal=515&pagina=2), [LC nº 222/2025, arts. 22–23](https://www2.camara.leg.br/legin/fed/leicom/2025/leicomplementar-222-26-novembro-2025-798353-publicacaooriginal-177116-pl.html).

## Correções feitas

| Onde | Problema | Causa | Evidência | Correção |
|---|---|---|---|---|
| Arts. 5º, 6º e 7º | Três dispositivos com indicação de veto desapareceram do rascunho | `estruturar.py` identificou linhas nas duas bordas como repetidas após normalizar números | Compilação da Câmara, pp. 2–3, e DOU original, p. 1, coluna esquerda | Restauradas três linhas em um bloco único com `corrigir.py` |

## Conferência

- O texto revisado e a faixa normativa da compilação atualizada coincidem palavra por palavra após retirar a marcação do Markdown e normalizar espaços. Conferidos 15 artigos, 22 incisos e um parágrafo único. A lei não contém anexos, tabelas ou fórmulas.
- As imagens do DOU original confirmam a ementa, o capítulo vetado, a sequência de artigos e os números de composição da Comissão. A página do DOU de 05/08/2022 confirma que a promulgação da mesma lei começa na coluna esquerda e que os incisos finais do art. 3º e o art. 4º continuam no topo da coluna direita, antes da Lei nº 14.300.
- As duas redações dos incisos I e II do caput do art. 4º foram cotejadas com a promulgação e com o art. 22 da LC nº 222/2025. As notas registram a regra de transição do art. 23, II. Foram mantidas as anotações da compilação da Câmara, com explicação da rejeição parcial do veto. [Ficha da Câmara](https://www2.camara.leg.br/legin/fed/lei/2021/lei-14260-8-dezembro-2021-792071-norma-pl.html).
- As cópias operacionais de `checar.py` e `md_para_base.py` foram transcritas das partes aplicáveis aos pilotos recebidas em texto. A comparação independente confirma que o texto normativo do Markdown revisado corresponde à compilação oficial. A única diferença de palavras na conversão à base é “Federal”, no título editorial.

## Erros do original corrigidos

Nenhum.

## Erros do original mantidos

Nenhum identificado no texto normativo. A atribuição de manutenção do dispositivo nas anotações editoriais da Câmara acompanha a fonte. A ficha e o DOU documentam a rejeição do veto para os dispositivos promulgados.

## Dúvidas para Leo

A LC nº 222/2025 e as Leis nº 9.249/1995 e nº 9.532/1997 estão fora do acervo e ficam com links pendentes. O Decreto nº 12.106/2024 já registra a regulamentação no sentido inverso e não precisou de edição.
