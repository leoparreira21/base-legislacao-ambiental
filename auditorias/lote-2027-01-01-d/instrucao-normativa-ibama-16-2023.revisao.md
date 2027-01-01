# IN Ibama nº 16/2023

**Linha 977. Triagem de fonte, sem transcrição revisada.**

- Epígrafe confirmada como 1º de junho de 2023. Publicação em 05/06/2023, DOU 106, Seção 1, p. 242. A página abre com a continuação da norma anterior. A epígrafe da IN 16 aparece depois da assinatura do ato anterior. [DOU, p. 242](https://pesquisa.in.gov.br/imprensa/servlet/INPDFViewer?captchafield=firstAccess&data=05%2F06%2F2023&jornal=515&pagina=242)
- A página HTML do ato identifica a publicação e apresenta o conteúdo da norma. Sua impressão hospedada no Sinproquim tem cinco páginas. [DOU em HTML](https://www.in.gov.br/en/web/dou/-/instrucao-normativa-n-16-de-1-de-junho-de-2023-487880443) [Espelho da impressão](https://sinproquim.org.br/wp-content/uploads/2023/06/INSTRUCAO-NORMATIVA-No-16-DE-1o-DE-JUNHO-DE-2023.pdf)
- A leitura preliminar da cópia identificou 16 artigos. As imagens das pp. 3–5 mostram a fórmula descrita no art. 15, as cinco tabelas do Anexo e os dois quadros de fórmulas. A Tabela IV continua entre as pp. 4 e 5. As cinco tabelas apresentam, respectivamente, 6, 14, 7, 5 e 5 linhas de dados. [Impressão, pp. 3–5](https://sinproquim.org.br/wp-content/uploads/2023/06/INSTRUCAO-NORMATIVA-No-16-DE-1o-DE-JUNHO-DE-2023.pdf#page=3)
- Enquadramento preliminar como diretora porque os dispositivos estabelecem critérios próprios para dosimetria da multa prevista no art. 64 do Decreto 6.514/2008. O art. 16 prevê entrada em vigor no primeiro dia útil do mês seguinte à publicação. A vigência atual e eventuais retificações ou alterações seguem por conferir. [DOU em HTML](https://www.in.gov.br/en/web/dou/-/instrucao-normativa-n-16-de-1-de-junho-de-2023-487880443)

**Pendente.** Transcrever com a skill indicada, confrontar integralmente o Markdown com a fonte, cotejar números e fórmulas com as páginas certificadas do anexo e registrar divergências. Nenhuma correção de transcrição efetuada.

## Preparação dos insumos

A impressão de cinco páginas foi renderizada integralmente. A p. 2 confirma que o art. 5º usa `XI` tanto em “formulador” quanto em “manipulador”, intercalados pelo inciso `X`. O rascunho preliminar preserva os dois rótulos. A conversão final deve atribuir IDs distintos. [Impressão, p. 2](https://sinproquim.org.br/wp-content/uploads/2023/06/INSTRUCAO-NORMATIVA-No-16-DE-1o-DE-JUNHO-DE-2023.pdf#page=2)

O PDF tem SHA-256 `4ebccd673bc3a2f62d1a9741b97f3d5478bcb9e46a6c412e94e8e2e19365a977`. Foram preparados, no espaço privado de trabalho, a extração de texto em duas disposições e um rascunho conforme o contrato visível da primeira skill. A revisão com a skill indicada segue pendente.

## Revisão concluída

Entrada da primeira skill com 16 artigos, 10 parágrafos, 23 incisos, cinco tabelas e dois quadros. As imagens das cinco páginas da impressão foram consultadas, incluindo o início do ato na edição certificada. Os scripts de extração, montagem de tabelas, checagem, localização, correção e conversão foram usados. A edição certificada das páginas seguintes à p. 242 não estava disponível para cotejo visual neste executor. Os demais dispositivos e o anexo foram cotejados com a versão HTML do DOU e a impressão de cinco páginas desse texto.

| Onde | Problema | Causa | Evidência | Correção |
|---|---|---|---|---|
| Preâmbulo e art. 16 | Quebra no nome do órgão e assinatura anexada ao caput | Diagramação e agrupamento automático | pp. 1 e 4 | Recomposto o preâmbulo e removida a assinatura |
| Tabelas I a V | Títulos soltos, cabeçalho em níveis e célula mesclada | Montagem automática | pp. 4–5 | Títulos preservados, cabeçalhos normalizados e célula mesclada explicitada |
| Quadros I e II | Fórmulas e legendas aglutinadas, com rodapé da impressão | Quadros de uma coluna fora da extração de tabelas | p. 5 | Repostos os dois quadros e removido o rodapé |
| Primeira linha dos Quadros I e II | Uma célula separada em duas linhas | Montagem manual | p. 5 | Reunida a fórmula com a primeira parte da legenda por correção exata |

A checagem posterior retornou 0 erros, 4 suspeitas e 16 informações. As suspeitas tratam de duas quebras de sequência devidas à duplicação original de XI, de um cabeçalho de impressão excluído e da ordem de leitura de colunas da Tabela IV. O conversor sinalizou o ID duplicado, resolvido na base sem mudar nenhum rótulo.

A IN é diretora porque estabelece critérios próprios de dosimetria, sem alterar ou revogar outra norma. O cadastro do Ibama registra situação em vigor e não informa alterações. A remissão à Lei nº 7.802/1989 consta no original e foi preservada, com nota sobre a lei posterior. Os cinco temas foram normalizados e passaram pela revisão especializada, sem criação de tags. Uso `norma` com âmbito restrito à dosimetria de multa por agrotóxicos. A relação com o Decreto nº 6.514/2008 foi registrada nos dois arquivos.

O validador da base retornou 0 erros e 1.502 avisos. O aviso novo agrupa as cinco normas citadas ainda ausentes do acervo. O verificador `--afetados` não encontrou remissões a dispositivos alterados ou revogados deste ato. O teste local de geração HTML confirmou a representação das duas fórmulas em MathML. O comparador da skill apontou somente a sigla acrescentada na epígrafe, a repetição do cabeçalho vinculado da Tabela I e os comandos de representação das fórmulas. O anexo tem 53 linhas de dados (6 + 14 + 7 + 5 + 5 nas tabelas, 8 + 8 nos quadros).
