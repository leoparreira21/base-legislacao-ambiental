# IN Ibama 16/2022 — conferência preliminar

Linha 967. Assinatura em 25/11/2022. Publicação no DOU nº 227 de 05/12/2022, Seção 1, a partir da p. 77. O art. 20 fixa a entrada em vigor em 05/12/2022. A ficha do Ibama registra a situação “Em vigor” e não lista alterações. [Ficha](https://www.ibama.gov.br/component/legislacao/?view=legislacao&force=1&legislacao=139202) · [DOU](https://www.in.gov.br/web/dou/-/instrucao-normativa-n-16-de-25-de-novembro-de-2022-448030474)

## Fontes e cobertura

- A íntegra em HTML no Ibama contém os arts. 1º a 20, cinco anexos e cinco referências a imagens. O PDF de 12 páginas hospedado pelo SIGAM reproduz o HTML do DOU publicado e inclui as cinco imagens. PDF SHA-256 `51e90650114f22f232fc81ee6b0feda3bdee055b5c50c9dbe04111dc2782980e`. [HTML do Ibama](https://www.ibama.gov.br/component/legislacao/?view=legislacao&legislacao=139202) · [PDF do SIGAM](https://isigam.ambiente.sp.gov.br/sigam3/Repositorio/571/Documentos/IN16.pdf)
- No PDF, texto principal nas pp. 1–4, Anexo I nas pp. 4–5, Anexo II nas pp. 5–6, Anexo III nas pp. 6–7, Anexo IV nas pp. 7–8 e Anexo V nas pp. 8–12. A renderização das pp. 4, 5, 6, 8, 10 e 12 foi inspecionada para localizar a alteração, os campos e cláusulas do modelo, o exemplo gráfico de AUTEX, o início da tabela de rendimento e os exemplos de DOF+. Há quatro páginas de modelos no Anexo V. No Anexo I, os campos em branco acompanham cláusulas e notas de perfis de acesso com conteúdo próprio.
- A extração de apoio em Markdown a partir do HTML preservou os cinco anexos e vinculou as cinco imagens extraídas do PDF. Os arquivos estão em `/workspace/scratch/lote-c/extracao/`. A edição certificada retornou verificação de acesso nesta sessão. Cotejo linha a linha, contagem das linhas da tabela por imagem e confirmação de eventuais retificações seguem pendentes. Nenhuma correção foi aplicada à base.

## Efeitos e divergências a conferir

- Mista. Os arts. 1º a 18 trazem regras próprias de DOF+, rastreabilidade, conversão e transição. O art. 19 dá nova redação a quatro dispositivos da IN 21/2014, já compilados na base. Preservar `art35_par4`, `art48_par1u`, `art61_par3` e `art61_par4` na mãe.
- O art. 12 remete aos arts. 54 e 56 da “Instrução Normativa nº 21/2021”. A remissão precisa de nota e cotejo antes de ser ligada à IN 21/2014, cujos arts. 54 e 56 tratam dos assuntos correspondentes. [Íntegra do Ibama](https://www.ibama.gov.br/component/legislacao/?view=legislacao&legislacao=139202)
- Na p. 4 do PDF e no HTML do Ibama, a redação do art. 61, § 4º, traz “transação específica sistema”. A versão atualmente compilada na base tem “transação específica no sistema”. O cotejo com a publicação certificada deve preceder qualquer ajuste no arquivo existente. [PDF do SIGAM, p. 4](https://isigam.ambiente.sp.gov.br/sigam3/Repositorio/571/Documentos/IN16.pdf#page=4)

## Revisão da transcrição para incorporação

Após o recebimento dos scripts, foram executados estruturar.py, tabelas.py (marcar e montar), checar.py (antes e depois), localizar.py, corrigir.py e md_para_base.py. O extrator de tabelas classificou a moldura da impressão como tabela em páginas de prosa e uniu linhas legítimas do Anexo III. O rascunho final de entrada foi montado a partir do HTML oficial integral, cotejado com o PDF. O corpo contém 1.956 palavras em correspondência com o HTML oficial antes da conversão. A conferência do conversor encontrou semelhança de 0,9996. As duas diferenças editoriais são a sigla IBAMA na epígrafe e o endereço relativo da imagem do Anexo II.

| Onde | Causa | Evidência | Tratamento |
| --- | --- | --- | --- |
| Anexo II | Formato do exemplo gráfico | PDF p. 5 | Imagem original da AUTEX preservada e incorporada ao item com ID de figura. |
| Anexo III | Prosa capturada como tabela, agregação indevida de linhas e diferença de ordem na extração | PDF pp. 6–7 e HTML oficial | Conferência visual de 23 linhas, com continuação explícita do item a processar em cada linha. |
| Anexos I e V | Modelo combinado com cláusulas, campos em branco e espelhos | PDF pp. 4–5 e 8–12 | O Anexo I mantém cláusulas e perfis de acesso. O Anexo V identifica o modelo; os quatro espelhos constam da reprodução oficial. |
| Epígrafe | T4 no checador | PDF p. 1 e HTML oficial | O documento inicia pelo preâmbulo. A ementa do frontmatter provém do art. 1º, sem inserir uma ementa fictícia na transcrição. |

A remissão do preâmbulo ao art. 9º da Resolução CONAMA 497/2020 foi preservada. O art. 9º está na Resolução CONAMA 411/2009, com redação dada pelo art. 1º da Resolução 497/2020. As remissões suspeitas no art. 4º, § 2º, e no art. 12 estão nas notas. O art. 61, § 4º, foi mantido como no original na citação e como no compilado oficial na norma-mãe. Os IDs existentes foram preservados e as anotações dos quatro dispositivos apontam para a redação correspondente no art. 19. Âmbito setorial e uso como norma inteira. As nove tags passaram pelo normalizador e já existiam na base.
