# Base de Legislação Ambiental (Markdown)

Normas de licenciamento ambiental convertidas em Markdown, uma norma por arquivo, com identificação de cada dispositivo, links entre normas e tags temáticas no frontmatter. Pensada para consulta por IA (RAG) e para leitura no Obsidian.

## Estrutura

```
normas/            um arquivo .md por norma
normas/anexos/     anexos de diretrizes de estudos e termos de referência (tipo 2), um arquivo por anexo
normas/comentarios/ comentários oficiais a uma norma (ex.: versão comentada da Anvisa), um arquivo por documento
normas/auxiliares/ normas auxiliares: só alteram ou revogam outras (ver "Normas diretoras, mistas e auxiliares")
scripts/validar.py validação da base (rodar antes de cada commit)
scripts/conversor_planalto/ conversor de PDF compilado (Planalto/Câmara) para o padrão da base
scripts/conversor_sia/ conversor das páginas do SIA (celepar7.pr.gov.br/sia) para o padrão da base (rascunho + relatório); portal.py usa o portal legislacao.pr.gov.br para leis e decretos estaduais
scripts/triar_fila.py monta fila/fila.csv a partir da planilha de normas a incluir
fila/fila.csv      fila de normas a incluir: fonte, prioridade, situação, lote e responsável (ver "Fila de inclusão")
html/              versão HTML de consulta de cada norma e catalogo.js (gerados por scripts/gerar_html.py; não editar à mão)
biblioteca/        código-fonte da biblioteca (site/biblioteca.html): lista das normas com busca, filtros e leitor
tags.md            lista das tags em uso (gerada pelo script)
observacoes.md     índice das observações de aplicação (gerado pelo script)
glossario.md       termos técnicos já pesquisados, com fonte (reaproveitado pelos agentes)
licoes.md          armadilhas e contornos registrados pelos agentes (ver CLAUDE.md)
```

## Padrão das normas

### Nome do arquivo
`tipo-orgao/esfera-numero-ano.md`, tudo em minúsculas, sem acento e sem pontos no número.
Exemplos: `lei-estadual-22252-2024`, `decreto-estadual-9541-2025`, `resolucao-cema-107-2020`, `lei-federal-12651-2012`, `lei-complementar-federal-140-2011`, `resolucao-conjunta-sedest-iat-6-2023`.

Outros tipos (propostas de 09/11/2026, em uso): `constituicao-federal-1988` (`tipo: constituicao`, `numero: "s/n"`), `emenda-constitucional-federal-N-AAAA`, `emenda-constitucional-revisao-federal-N-AAAA`, `decreto-lei-federal-N-AAAA`, `medida-provisoria-N-AAAA`. Artigo com milhar ("Art. 1.015"): ID `art1015`, rótulo como no original.

### Frontmatter
Nos títulos de exibição (`norma` e cabeçalho `#`), separe os milhares do número do ato com ponto: `21.023/2022`, `9.541/2025`. O **ano** continua sem ponto e o número do ato nos campos técnicos (`numero`, `arquivo`, IDs e links) continua sem separadores. Não se altera o texto legal transcrito para aplicar essa regra.

```yaml
norma: Decreto Estadual nº 9.541/2025
arquivo: decreto-estadual-9541-2025      # igual ao nome do arquivo
tipo: decreto
esfera: estadual
uf: PR
numero: 9541
ano: 2025
data_assinatura: 2025-04-10
ementa: "..."
situacao: vigente                        # vigente | revogada
nomes_alternativos: ["..."]              # só se a norma tiver nome popular (ver abaixo)
regulamenta: ["[[lei-estadual-22252-2024]]"]
regulamentado_por: []                    # só em leis
altera: []
alterado_por: ["[[decreto-estadual-12799-2026]]"]
revoga: [...]
revogado_por: []
cita: [...]
tags: [...]                              # tags temáticas da norma (só aqui, nunca no corpo)
fonte: ...
```
`nomes_alternativos` guarda o **nome popular** da norma (decisão de Leo, 28/12/2026): "Política Nacional de Resíduos Sólidos" e "PNRS", "Novo Código Florestal", "Lei Florestal do Paraná". Norma sem nome popular fica sem o campo (o âmbito dela vai em `consultas/notas-verdes.json`, abaixo); não usar para assunto nem para repetir o título ("CONAMA 517"). Os dois primeiros aparecem em verde sob o título na biblioteca; os demais, e os que trazem o número da norma ("LC 140"), valem só na busca. Contam na busca da lista e, como título, na consulta simples (coluna `apelido` do D1). O campo `apelido` foi unificado neste.

**Nota verde de âmbito** (decisão de Leo, 28/12/2026): toda norma vigente de `normas/` (diretora ou mista) sem nome popular recebe, em `consultas/notas-verdes.json`, **uma única expressão** sobre o seu âmbito: `"resolucao-conama-520-2026": "Padrões de lançamento de efluentes"`. Expressão curta, sem ponto final, sem número da própria norma e sem repetir o título; norma que só ajusta outra recebe o assunto tratado. Aparece em verde sob o título e conta na busca da lista, mas não na consulta simples nem na busca por sentido. Fica fora do frontmatter para que mudar a expressão não recarregue a norma no D1 (a recarga troca os ids e obriga a refazer os vetores). Revogadas, auxiliares e anexos não recebem; ao revogar uma norma ou dar a ela um nome popular, tire a linha dela do arquivo. O `scripts/validar.py` avisa das que faltam ou sobram.

As relações são **recíprocas**: se A `altera` B, B tem A em `alterado_por`. O mesmo vale para `revoga`/`revogado_por` e `regulamenta`/`regulamentado_por`.

### Cabeçalho: um só título e uma só ementa
Decisão de Leo (16/12/2026). Todo arquivo de norma abre com **um** título e **um** cabeçalho, nesta ordem:
1. `# Título {#arquivo}`: o nome e a data do ato, como no campo `norma` ("Lei Federal nº 15.022, de 13 de novembro de 2024").
2. `> **Ementa:** ...` (ou `> **Súmula:** ...`): a ementa **uma vez só**, com os links para as normas citadas nela (a redação do original, e não a do cadastro em maiúsculas).
3. Notas de cabeçalho que o original traz (`> **Publicação:**`, "(Vide ...)", "Mensagem de veto"), o preâmbulo ("O PRESIDENTE DA REPÚBLICA...", "Considerando...", "RESOLVE:") e então o primeiro artigo.

A epígrafe do original ("LEI Nº 15.022, DE 13 DE NOVEMBRO DE 2024") **não é transcrita**, porque repete o título, e o parágrafo de ementa copiado do original também não, porque repete a ementa. Se o original traz a ementa com links e o cadastro a traz sem, vale a do original, na linha `> **Ementa:**`. Se a ementa do original difere da do cadastro (ementa com redação dada por outra norma), vale a do original e a nota "(Ementa com redação dada pela ...)" fica junto dela.
`python scripts/validar.py` aponta como erro o cabeçalho que repete a epígrafe ou a ementa, e `python scripts/uniformizar_cabecalho.py --aplicar` corrige o arquivo. O `importar_ctresb.py` já chama essa correção.

### Hierarquia e IDs (padrão LexML)
| Dispositivo | ID | Exemplo de rótulo |
|---|---|---|
| Artigo | `art5` | `###### Art. 5º {#art5}` |
| Caput | `art5_cpt` | `**Art. 5º, caput** {#art5_cpt}` |
| Parágrafo | `art5_par2` | `**Art. 5º, § 2º** {#art5_par2}` |
| Parágrafo único | `art5_par1u` | `**Art. 5º, parágrafo único** {#art5_par1u}` |
| Inciso do caput | `art5_cpt_inc3` | `- **Art. 5º, caput, inciso III** {#art5_cpt_inc3}` |
| Inciso de parágrafo | `art5_par2_inc3` | `- **Art. 5º, § 2º, inciso III** {#art5_par2_inc3}` |
| Alínea | `art5_cpt_inc3_alia` | `  - **Art. 5º, caput, inciso III, alínea "a"** {#art5_cpt_inc3_alia}` |
| Item | `art5_cpt_inc3_alia_ite1` | |
| Artigo com letra (Art. 5º-A) | `art5-a` | |
| Tabela no corpo de um artigo | `art14_tab1` | `**Art. 14, Tabela I**` |
| Linha de tabela no corpo de um artigo | `art14_tab1_lin3` | `- **Art. 14, Tabela I, linha 3**` |

Títulos, capítulos e seções usam `##`, `###`, `####` e `#####`; artigos usam `######`. Em códigos com seis níveis (Parte, Livro, Título, Capítulo, Seção, Subseção), a Parte entra no título do seu primeiro Livro e Seção e Subseção ficam ambas em `#####`. Na Constituição, o ADCT fica no mesmo arquivo, sob `## ATO DAS DISPOSIÇÕES CONSTITUCIONAIS TRANSITÓRIAS {#adct}`, com IDs prefixados (`adct_art1`, `adct_art2_par1`).

### Links
- Para outra norma: `[[lei-federal-12651-2012#art3|incisos VIII e IX do art. 3º da Lei 12.651/2012]]`
- Dentro da mesma norma: `[[#art13_cpt_inc4|inciso IV]]`
- Uma norma que ainda não está na base recebe o link mesmo assim. Ele fica pendente e passa a funcionar quando o arquivo for adicionado com esse nome.

### Tags
- As tags temáticas ficam **só no frontmatter** (`tags: [...]`, a tabela de propriedades do Obsidian). Nem o artigo nem o dispositivo levam tag temática; `python scripts/validar.py` dá erro se encontrar uma no corpo.
- Formato: minúsculas, sem acento, singular, hífen entre palavras (`supressao-vegetacao`).
- Reaproveite as tags de `tags.md` (gerado do frontmatter) antes de criar uma nova. Antes de gravar as tags de uma norma nova, passe a lista por `python scripts/normalizar_tags.py`: ela troca tags já mescladas pelo destino, descarta as já excluídas (histórico em `consultas/historico-tags.json`) e aponta as parecidas com as existentes.
- Para excluir tags de toda a base: `python scripts/excluir_tags.py --aplicar tag1 tag2` (frontmatter, taxonomia e `tags.md`; recusa as tags de controle). Sem `--aplicar`, só simula.
- Para mesclar tags que representam a mesma coisa: `python scripts/excluir_tags.py --aplicar --mesclar destino origem1 origem2` (as origens viram o destino no frontmatter e aliases na taxonomia).
- Para renomear uma tag: `python scripts/excluir_tags.py --aplicar --renomear atual novo` (recusa um nome que já existe; nesse caso é mescla). O nome também é trocado em `consultas/formas-tags.json` e `consultas/tags-sem-tema.json`, e o antigo fica como alias.
- Para mudar tags de grupo: `python scripts/excluir_tags.py --aplicar --grupo tema/agua tag1 tag2` (só a taxonomia; os grupos são os do campo `grupos` de `consultas/taxonomia-tags.proposta.json`).
- Exceção: as tags de controle `#revogado`, `#redacao-alterada`, `#incluido`, `#inconstitucional` e `#anexo-pendente` continuam no dispositivo, porque marcam a situação do texto (a página HTML acinzenta o revogado e `--afetados` acha remissões a dispositivos alterados). No artigo inteiro, elas vão numa linha `Tags:` logo abaixo do cabeçalho.

### Fidelidade ao texto
O texto é transcrito **exatamente como publicado**, com os erros do original. Os erros ficam registrados na seção final `## Notas de transcrição`, e os links seguem a letra da norma, salvo exceção registrada nessa seção.

## Normas Regulamentadoras (NR)

As NRs do MTE não têm artigos: os dispositivos são **itens** numerados (1, 1.1, 1.1.1, 1.1.1.1...) e **subitens** marcados por letra, romano ou outro caractere. Regras (aprovadas em 27/11/2026, a partir da NR-01; NR-13, NR-31 e NR-32 já seguiam o mesmo padrão):

**Arquivo e frontmatter.** `norma-regulamentadora-federal-N-AAAA`, com o ano da portaria que aprovou a NR (NR-1 a NR-28: Portaria MTb 3.214/1978 → 1978; NR-29 1997, NR-30 2002, NR-31 e NR-32 2005, NR-33 2006, NR-34 2011, NR-35 2012, NR-36 2013, NR-37 2018, NR-38 2022; conferir no PDF). `tipo: norma-regulamentadora`, `numero: N`, `publicacao` (portaria de aprovação e DOU), `orgao: Ministério do Trabalho e Emprego`, `texto: compilado (atualizado até a Portaria ...)`. A tabela de portarias da capa vira `alterado_por` e o `## Histórico de alterações`; a portaria de aprovação entra só no histórico e na ementa citada (`>`). Cabeçalho, sumários e rodapé ("Este texto não substitui o publicado no DOU") não são transcritos.

**Itens numerados.** ID `ite` + número com hífens; rótulo `Item` + número; cada item é um parágrafo próprio, na ordem do PDF (mesmo fora da sequência):
```markdown
**Item 1.5.3.1** {#ite1-5-3-1} A organização deve implementar ...
```

**Títulos.** Item numerado que só dá nome a um grupo (sem pontuação final, seguido de subitem dele, e que não é oração: "1.5.3 Responsabilidades", mas não "1.8.1 O Microempreendedor Individual - MEI está dispensado...") vira cabeçalho, com profundidade igual ao número de níveis: `## 1.5 ... {#ite1-5}`, `### 1.5.3 ... {#ite1-5-3}`, `#### 1.5.4.2 ... {#ite1-5-4-2}`, do 5º nível em diante `#####`. Os itens de 2 níveis do corpo (1.1, 1.2...) são sempre títulos. Intertítulo sem número ("Aproveitamento de treinamentos entre organizações") vira cabeçalho um nível abaixo do título em que está, com ID `<título>_subN` (`### ... {#ite1-7_sub2}`).

**Subitens** (lista aninhada sob o item, rótulo completo):
| Marca no original | ID | Rótulo |
|---|---|---|
| `a)` | `ite1-4-1_alib` | `Item 1.4.1, alínea "b"` |
| `I.`, `I -`, `I)` | `ite1-4-1_alib_inc2` | `Item 1.4.1, alínea "b", inciso II` |
| `1)` | `..._ite1` | `..., item 1` |
| `•`, `-`, `–` (marcador gráfico) | `..._mrc1` | `..., marcador 1` |

O romano é filho da alínea que o precede no mesmo item; sem alínea antes, é filho do item. Alínea que vem depois de romanos sem alínea anterior é filha do romano.

**Anexos.** Anexo de NR é normativo (tipo 3), mesmo com figuras e quadros: fica no arquivo da norma, `## ANEXO II DA NR-01 – Título como no original {#anexo2}`. Itens do anexo: `**Anexo II, item 2.1.1** {#anexo2_ite2-1-1}`; título de 1º nível do anexo `### 1 Objetivo {#anexo2_ite1}` (um nível a mais que no corpo). Anexo ou seção de **termos e definições / glossário**: um termo por linha, `**Anexo I, linha 5** {#anexo1_lin5} Termo: definição` (em seção numerada do anexo, `anexo2_ite6_lin3`; glossário no corpo, `glossario_linN`); "Observação:" ou "Nota:" logo após um termo fica na mesma linha. Tabelas e figuras seguem o padrão geral (`anexoN_tabT_linM`, `anexoN_figM`).

**Anotações oficiais.** As notas do MTE no fim do dispositivo ("(alterado pela Portaria ...)", "(incluída pela ...)") ficam em itálico, `*(...)*`, com link para a portaria, e o dispositivo recebe a tag de controle (`#redacao-alterada`, `#incluido`, `#revogado`). "(retificado ...)" e "(numeração retificada ...)" ficam sem tag. Caixa de anotação que cobre um item inteiro ("Redação dada pela Portaria ... / Entra em vigor em ...") vai logo abaixo do título do item, seguida de `Tags: #redacao-alterada`.

**Redações com prazo.** Quando o PDF traz duas redações ("vigente até ..." e a nova), fica só a que vigora na data da conversão (regra de 06/10/2026); a outra é descrita nas Notas de transcrição. Vigência futura: fica a redação publicada, com a anotação, e o ponto vai para Leo.

**Conversor.** `python scripts/conversor_nr/converter_nr.py NR.pdf --nr N --saida rascunho.md` gera o rascunho com essas regras (lê negrito e tamanho da letra pelo PyMuPDF) e lista no terminal os títulos deduzidos, parágrafos sem marcador e quebras de sequência. Depois de revisar e completar o frontmatter e as notas, `python scripts/conversor_nr/converter_nr.py --conferir NR.pdf normas/<arquivo>.md` compara o texto palavra por palavra (ignora marcadores).

## Anexos

Todo anexo tem uma seção no arquivo da norma: `### ANEXO V {#anexo5}`. O tratamento depende do conteúdo, e um mesmo anexo pode combinar tipos (cada parte segue a sua regra).

### Tipo 1: modelos (declarações, certidões, formulários, ART)
O conteúdo não é transcrito. A seção traz só uma linha: `Modelo de declaração de <nome da declaração>` (ou `Modelo de certidão de ...`, `Modelo de ...`), usando o nome dado pelo próprio texto da norma.

### Tipo 2: diretrizes de estudos técnicos e termos de referência
Vão para um arquivo próprio em `normas/anexos/<arquivo-da-norma>-anexoN.md`, invocado só quando a atividade corresponde. No arquivo da norma, a seção do anexo tem apenas o título e o link para esse arquivo.

Frontmatter do arquivo do anexo:
```yaml
anexo: ANEXO VIII
norma_mae: "[[instrucao-normativa-iat-65-2025]]"
arquivo: instrucao-normativa-iat-65-2025-anexo8
tipo_anexo: diretriz-estudo            # diretriz-estudo | termo-referencia
estudo: PBCA                           # sigla do estudo
atividades: [industria]                # atividades às quais o anexo se aplica
modalidades: [las, lasa, lasr]         # licenças em que o estudo é exigido
tags: [...]
```
Corpo, em duas partes separadas:
1. `## Texto do anexo`: transcrição fiel, com IDs `anexo8_lin1`, `anexo8_tab2_lin3`.
2. `## Síntese do conversor (não é texto normativo)`: o que o estudo deve conter, organizado por tópico, com os termos técnicos explicados e as **fontes citadas**. Os termos pesquisados entram também no `glossario.md`.

Procedimento (subagentes): (a) localizar a atividade e as modalidades a que o anexo se aplica; (b) interpretação do texto técnico; (c) pesquisa na web dos termos e expressões sem contexto, consultando antes o `glossario.md`; (d) organização em Markdown no padrão da base.

### Tipo 3: conteúdo normativo (definições institucionais, regulamentações, limites quantitativos, condições, enquadramento)
É tratado como norma, igual ao corpo principal, e fica no arquivo da norma como lista, uma entrada por disposição ou linha de tabela:
- disposição do texto do anexo: `{#anexo5_lin2}` (2ª disposição do ANEXO V);
- linha de tabela: `{#anexo5_tab3_lin2}` (2ª linha da Tabela 3 do ANEXO V).

Cada entrada é autossuficiente: células mescladas são desfeitas repetindo o valor em cada linha, linhas partidas entre páginas são unidas e cabeçalhos repetidos por página são removidos (registrar isso nas Notas de transcrição). Formato de uma linha de tabela:
```markdown
- **Anexo II, Tabela 1, linha 6** {#anexo2_tab1_lin6} #industria-madeira Tipologia: Ind. da madeira | Atividade: Fabricação de móveis com predominância de madeira | Limite: Área até 2.000 m²; Não utilize matéria prima de origem nativa.
```
Tabelas são lidas das imagens das páginas, não do texto extraído, e o número de linhas é conferido contra o PDF.

Tabelas que ficam no corpo de um artigo (e não num anexo), como os padrões de qualidade das resoluções CONAMA, seguem as mesmas regras, com ID `artN_tabT_linM`, em que T é o número da tabela no original (Tabela I = 1). Tabela sem título nem número no original (em artigo ou anexo) é numerada pelo conversor na ordem em que aparece na norma, com um título descritivo marcado "(sem título no original)", e o tratamento fica registrado nas Notas de transcrição. Formato:
```markdown
- **Art. 14, Tabela I, linha 4** {#art14_tab1_lin4} PARÂMETROS INORGÂNICOS: Alumínio dissolvido | VALOR MÁXIMO: 0,1 mg/L Al
```

## Comentários oficiais

Documentos interpretativos publicados pelo órgão (por exemplo, a "RDC nº 222/2018 Comentada" da Anvisa) não são texto normativo e ficam separados da norma, em `normas/comentarios/<arquivo-da-norma>-coment.md`.

Frontmatter:
```yaml
documento: RDC nº 222/2018 Comentada
norma_mae: "[[rdc-anvisa-222-2018]]"
arquivo: rdc-anvisa-222-2018-coment
tipo_documento: comentario
autor: "..."
data: 2018-06-11
natureza: "Orientação interpretativa ..., sem força normativa."
cita: [...]
tags: [...]
fonte: "..."
```

Cada comentário leva o ID do dispositivo comentado com o sufixo `_coment` e começa com o link direto para ele:
```markdown
**Comentário: Art. 5º, § 1º** {#art5_par1_coment} → [[rdc-anvisa-222-2018#art5_par1|Art. 5º, § 1º]]

Texto do comentário...
```
Na norma, o dispositivo comentado termina com o link de volta: `[[rdc-anvisa-222-2018-coment#art5_par1_coment|(comentário)]]`, e o frontmatter da norma aponta o arquivo em `comentarios:`. Comentários gerais de capítulo ou seção usam o ID do título na norma (`cap3_sec1` → `cap3_sec1_coment`); por isso, nas normas com comentários, capítulos e seções recebem ID (`## CAPÍTULO III – ... {#cap3}`, `### Seção I – ... {#cap3_sec1}`). O arquivo de comentários não repete o texto dos dispositivos: vale o texto oficial, e as diferenças entre a versão comentada e a oficial ficam nas notas de transcrição da norma. O `validar.py` confere se cada `X_coment` tem o dispositivo `X` na norma-mãe.

## Observações de aplicação

Análises feitas com Leo sobre como aplicar a norma (pedido de Leo, 30/12/2026). Guardam o histórico das conclusões, ficam **no arquivo da própria norma** e não são texto normativo. Não confundir com "Comentários oficiais", que são do órgão.

A seção vem depois de "Relação com outras normas" e antes das "Notas de transcrição", com uma subseção numerada por análise:
```markdown
## Observações de aplicação {#observacoes-aplicacao}

*Análises feitas com Leo sobre casos concretos. São interpretação, não texto normativo: ...*

### Observação 1 – Título curto {#obs1}

- **Data:** 30/12/2026
- **Pergunta:** a dúvida que motivou a análise.
- **Conclusão:** a resposta, direta.
- **Fundamento:** dispositivos, com links.
- **Dispositivos:** [[#art11_cpt|art. 11, caput]]; [[#anexo2|Anexo II]]
```
- `Data`, `Pergunta`, `Conclusão`, `Fundamento` e `Dispositivos` são obrigatórios. Opcionais: `Ponto em aberto`, `Confirmação externa` (com a data da consulta) e outros que o caso pedir.
- `Dispositivos` lista só os da própria norma. Na página HTML, cada um ganha o aviso "Ver Observação N", sem mudar o texto transcrito.
- Análise que envolve mais de uma norma: uma observação em cada, com link entre elas.
- A numeração não muda. Conclusão superada continua no arquivo, com o campo `Superada por` e o link para a nova.
- Só entra o que Leo pediu ou confirmou, sem dado de processo, empresa ou pessoa.
- `python scripts/validar.py` confere o formato, e `python scripts/validar.py --observacoes` regrava o índice `observacoes.md`. Como as demais seções editoriais, elas não entram na consulta no texto (D1); `scripts/consultar.py --interpretativo` as recupera.

## Fila de inclusão

`fila/fila.csv` (separador `;`, UTF-8 com BOM) lista as normas a incluir, montada por `python scripts/triar_fila.py <planilha.xlsx>` a partir da planilha "Normas SIA - conferência DER" (abas Normas, Conferência DER e Planilha1). Rodar de novo preserva `situacao`, `responsavel`, `lote` e `obs`; `python scripts/triar_fila.py --status` dá o resumo.

- `categoria`: `normativa`, `efeito-concreto` (RPPN de um imóvel, retificação, prorrogação, revogação simples: prioridade 4), `administrativa`, `exaurida`, `revogada` (as três últimas entram como `descartada` até decisão de Leo) ou `indefinida` (sem ementa).
- `prioridade`: 1 = leis, decretos e resoluções estaduais e atos da coletânea do DER; 2 = portarias IAP/IAT; 3 = SUDERHSA/SUREHMA; 4 = efeito concreto e federais do DER; 5 = demais federais.
- `situacao`: `pendente` → `em-andamento` (quem pegou o lote marca `responsavel` e `lote`, para duas ferramentas não pegarem a mesma norma) → `convertida` → `revisada` (depois da revisão de Leo); `na-base` quando o arquivo já existe; `descartada`.
- Fonte `sia`: `python scripts/conversor_sia/sia.py --lote N --prioridade P` (ou `sia.py <arquivo> ...`) grava o rascunho em `normas/` e um relatório por norma em `$SIA_CACHE` (padrão `~/.cache/sia`): palavras do SIA ausentes no Markdown, parágrafos sem marcador, IDs duplicados, ementa do cadastro, revogação/alteração detectada, anexos citados e tags sugeridas. O texto do SIA é redigitado (não é a publicação oficial). Revisar o relatório, as tags e a seção "Relação com outras normas", acrescentar `consultas/uso-normas.csv` (e `ambitos.json`, se setorial), compilar na norma alterada as alterações detectadas e marcar a fila (`sia.marcar`). Depois de editar à mão, não rodar de novo com `--forcar` (sobrescreve).
- Leis, leis complementares e decretos estaduais: preferir `python scripts/conversor_sia/portal.py <arquivo> ...`, que busca o texto no portal da Casa Civil (legislacao.pr.gov.br, visualização "Alterado"), já com as anotações de redação dada, incluído e revogado ligadas, e passa pelo mesmo `sia.py`. O texto do SIA dessas normas costuma ser OCR ruim e sem as alterações. A visualização "Compilado" do portal omite artigos revogados inteiros; não usar.

## Normas diretoras, mistas e auxiliares

Decisão de Leo (17/12/2026). Cada norma tem um papel, dado por `python scripts/classificar_normas.py`:

- **diretora**: não altera nem revoga outra norma; vale até ser revogada (ex.: Lei 12.651/2012, o Código Florestal);
- **mista**: altera ou revoga outra norma, mas tem ao menos um artigo com conteúdo próprio;
- **auxiliar**: altera ou revoga outra norma e todos os artigos dela são alteração, revogação, vigência ou veto. Só existe para mudar a diretora, cujo texto compilado já traz a mudança.

As auxiliares ficam em `normas/auxiliares/`, com `papel: auxiliar` e `tags: []`, sem âmbito (`consultas/ambitos.json`) e sem linha na planilha de uso (`consultas/uso-normas.csv`). **Nunca são resultado de busca** (simples, avançada ou por sentido): o Worker as exclui pela lista `auxiliares` de `/sentido/config.json` e a biblioteca as deixa fora da lista. A página HTML delas continua existindo, porque a diretora aponta para elas ("Redação dada pela..."): o link abre a auxiliar no leitor da biblioteca, com a indicação "Norma auxiliar" (lista `AUXILIARES_NORMAS` de `html/catalogo.js`). Só as tags das diretoras e das mistas entram em `tags.md`.

Norma nova que só altera ou revoga outras: converta normalmente (relações, texto compilado da diretora) e rode `python scripts/classificar_normas.py --aplicar`, que a move para `normas/auxiliares/`, marca `papel: auxiliar`, zera as tags e a tira de `ambitos.json` e `uso-normas.csv`. O `validar.py` avisa quando uma norma em `normas/` parece auxiliar e dá erro se uma auxiliar tiver tags ou não tiver `papel: auxiliar`.

## Alterações e revogações (texto compilado)

Quando uma norma nova altera, acrescenta ou revoga dispositivos de outra, **o arquivo da norma afetada é atualizado, nunca apagado**, porque outras normas linkam para os seus IDs.

**Só o texto em vigor (decisão de 06/10/2026, provisória).** Para priorizar a quantidade de normas na base sobre a completude de cada uma, a base não guarda, por enquanto, texto tachado: nem redações originais ou intermediárias, nem o conteúdo de dispositivos revogados. O texto removido continua no histórico do git. Atenção: o texto antigo ainda pode reger processos protocolados antes da mudança (ver, por exemplo, o art. 173 do Decreto 9.541/2025); nesses casos, consultar a publicação original.

| Caso | Como fica no arquivo da norma afetada |
|---|---|
| Nova redação | O texto novo fica no lugar, seguido de `*(Redação dada pelo [[norma-nova#artN\|Decreto nº X/AAAA]])*`. A redação anterior não é transcrita (por enquanto). O dispositivo recebe `#redacao-alterada`. |
| Dispositivo acrescentado | É inserido na posição correta, com ID novo, `#incluido` e `*(Incluído pelo [[...]])*`. |
| Revogação de dispositivo | O texto é removido; ficam o rótulo, o ID (que não muda), `#revogado` e `*(Revogado pelo [[...]])*`. |
| Declaração de inconstitucionalidade | O texto **fica**, tachado (`~~texto~~`; em linha de tabela, célula por célula), com `#inconstitucional` e `*(Declarado inconstitucional pelo STF, [Rp ou ADI nº](link do acórdão))*`. A nota fica fora do tachado. Se só parte do dispositivo foi atingida, sem a tag: só o trecho vai tachado, com a mesma nota. Os processos entram nas Notas de transcrição. (Decisão de Leo, 29/12/2026, provisória.) |
| Revogação total | O arquivo é mantido, com `situacao: revogada` e `revogado_por` preenchido. |

Além disso:
- A linha `Alterações:` logo abaixo do cabeçalho do artigo resume o que mudou.
- A tabela `## Histórico de alterações`, antes das notas de transcrição, registra cada mudança.
- O campo `texto: compilado (atualizado até ...)` fica no frontmatter.
- Na norma alteradora, cada nova redação aparece em citação (`>`) com ID próprio (`art1_cpt_alt1`) e link para o dispositivo alterado.

Para buscar o texto não revogado segundo o acervo, exclua os **dispositivos** marcados `#revogado` (que não têm mais texto) e eventuais **trechos** tachados remanescentes, preservando a redação atual. Não exclua o artigo inteiro por uma tag agregada nem uma linha inteira que também contenha texto atual. Norma com `situacao: revogada` só entra no modo histórico. Essa filtragem não certifica vigência externa nem resolve transição por data.

## Fórmulas

- Use `$...$` para cálculos em notação matemática: `$\text{CECR} = \left[\frac{\text{vazão do efluente}}{\text{vazão do efluente} + \text{vazão de referência do corpo receptor}}\right] \times 100$`.
- Preserve números, variáveis, ordem, sinais, agrupamentos e unidades do original. Use `_` e `^` para índices e expoentes (grupos entre chaves), `0{,}20` para vírgula decimal, `\text{...}` para palavras; letras de variáveis em itálico. `<sub>...</sub>` e `<sup>...</sup>` sem atributos podem aparecer no texto.
- Comandos aceitos: `\frac`, `\sqrt`, `\sum`, `\prod`, `\left`, `\right`, `\times`, `\cdot`, `\div`, `\pm`, `\leq`, `\geq`, `\neq`, `\approx`, `\text`, `\mathrm`, `\log`, `\ln`, `\exp`, `\min`, `\max`, `\lvert`, `\rvert`, `\%`, `\,` e letras gregas. Comando desconhecido é erro de geração; não deduza o cálculo.
- Pontuação final fora dos cifrões; não use barra vertical `|` em fórmula (separador de tabela). Valores monetários, datas, números de normas e limites simples continuam texto. Compare com o original caso a conversão tenha perdido a estrutura.
- O HTML gera MathML nativo com texto linear em `alttext`, utilizado pela carga de busca. Não edite o HTML gerado à mão.

## Validação
```
python scripts/validar.py                          # erros bloqueiam o commit
python scripts/validar.py --tags                   # atualiza tags.md
python scripts/validar.py --afetados NOME-DA-NORMA # outras normas que apontam para dispositivos revogados ou alterados
```

## Consulta em HTML (dispositivos com recolher/expandir)

`python scripts/gerar_html.py` grava em `html/` uma página por norma (e por comentário), mais `html/index.html` com a lista e `html/catalogo.js` (metadados de cada norma, para a biblioteca). Cada página é um arquivo único, abre direto no navegador e também é publicada no site (`/html/`).

A biblioteca (`site/biblioteca.html`, publicada em `/biblioteca.html`) reúne as páginas: lista das normas com busca (número, nome, apelido, órgão, ementa), filtros por esfera, situação e tipo, e leitor do texto ao lado. Ela lê `html/catalogo.js`, então norma nova aparece nela assim que `html/` é regerado; o comentário da RDC 222 fica de fora. Fonte e instruções de recompilação em `biblioteca/README.md`.

No Cloudflare (`biblioteca-legislacao-ambiental.leoparreira1007.workers.dev`), a biblioteca é a página inicial e ganha, à direita, a **consulta no texto**: busca full-text nos dispositivos de todas as normas, no banco D1 `legislacao-ambiental`, com resultado que abre a norma já no dispositivo. O Worker (`cloudflare/biblioteca/worker.mjs` + `wrangler.jsonc`) serve os arquivos montados por `scripts/montar_biblioteca.py` e a API em `/api/*` (`buscar`, com `agrupar=norma` para uma linha por norma e `slug=` para os dispositivos de uma norma; `buscar-avancado`, `listar`, `legislacao/:slug`, `estrutura/:slug`); é publicado pelo workflow `implantar-biblioteca.yml` a cada push no main. Não publique esse Worker pelo painel nem por outro projeto: a publicação substitui a configuração inteira, e sem a ligação `ASSETS` só a API responde. A faixa da consulta só aparece quando há `/api` (some no artefato e com a página aberta do disco). O D1 é carregado pelo próprio workflow, no passo "Carregar no D1", depois da publicação (`cloudflare/biblioteca/carga/carregar.sh`, que roda `carregar-d1.mjs`): a cada push no main, ele compara o commit atual com o da última carga registrada no D1 (tabela `carga_d1`) e, para cada norma cujo `normas/<slug>.md` ou `html/<slug>.html` mudou, apaga a norma e a grava de novo (um lote por norma, que o D1 roda como transação); norma cujo `.md` saiu da base (removida ou renomeada) é apagada do D1, e norma da base que falta no D1 entra sempre. Sem commit registrado (a primeira carga) ou com `--conferir`, ele também compara cada norma com o D1 (número e tamanho dos dispositivos, nome, súmula, situação, tags, apelido, atividades e órgão) e recarrega só as diferentes. Só a página de `html/` com `.md` em `normas/` conta como norma; o que está no D1 sem estar na base (ex.: `rdc-anvisa-222-2018-coment`) fica e aparece no log. A norma é revogada no D1 só pela `situacao` (ou `revogada: true`), nunca pela tag de controle `revogado`. Uma rodada cancelada ou com falha não avança o commit registrado, e a seguinte refaz o que faltou. Rodar o workflow à mão (Actions → implantar biblioteca → Run workflow) carrega o que faltar desde a última carga. Recarga completa ou simulação, localmente: `npm ci --prefix cloudflare/biblioteca/carga` e `node cloudflare/biblioteca/carga/carregar-d1.mjs --dry-run` (com `CF_API_TOKEN` e `CF_ACCOUNT_ID` ele lê o D1, cujo id vem do `wrangler.jsonc`; sem eles, só mostra o que o diff pediria; `--base <sha>`, `--slugs a,b`, `--todas`). O token `CLOUDFLARE_API_TOKEN` precisa da permissão D1 (Editar). Os testes (`testes/carga-d1.test.mjs`, SQLite em memória com o esquema do D1) rodam no `testar-consulta.yml` pelo `testes/test_carga_d1.py`. Depois da carga, o cron do Worker refaz os vetores das normas que mudaram.

A consulta tem três modos: **Simples**, **Avançada** e **Por sentido**. Na **Simples**, a lista por norma vem em três faixas (decisão de Leo, 06/12/2026): 1ª as normas com todos os termos no título (nome ou apelido; ex.: "conama"), 2ª as com todos os termos na súmula (ou parte no título e o resto na súmula; ex.: "conama efluentes"), 3ª as que só têm os termos no texto; dentro de cada faixa, a ordem continua a do BM25, e a norma da 1ª ou 2ª faixa sem nenhum dispositivo com todos os termos entra no fim da faixa dela, com 0 ocorrências (menos com filtro de tipo de dispositivo). A faixa vai no campo `faixa` e aparece como "no título"/"na súmula" no cartão. O modo por sentido (`/api/buscar?modo=sentido`) procura por semelhança de sentido, sem exigir as mesmas palavras: o Worker gera o vetor da pergunta (Workers AI, `@cf/baai/bge-m3`, 1024 dimensões) e consulta o índice Vectorize `legislacao-normas` (um vetor por norma, id = `legislacoes.id`, texto = nome + súmula + âmbito, `topK` 50). O segundo índice, `legislacao-dispositivos`, continua atualizado, mas **fora da busca**: por decisão de Leo (31/12/2026), ela devolve só normas até os artigos serem reconstruídos (um vetor por dispositivo, id = `dispositivos.id` do D1, metadados `norma` e `revogado`, texto = nome da norma + estrutura + rótulo completo + texto, até 8.000 caracteres, `topK` 50). A nota é a similaridade de cosseno exata (`returnValues: true`), sem outros pesos. Cada norma tem um **uso**, definido em `consultas/uso-normas.csv` (guia em `consultas/planilhas-sentido.md`): `norma` (o resultado é a norma inteira: INs do IAT, CONAMA de atividade específica), `dispositivo` (o resultado é o dispositivo: políticas e normas gerais) ou `ambos`; norma fora da planilha conta como `ambos`. O resultado é uma lista só: `normas` (até 20), de qualquer uso: primeiro as que têm o **âmbito citado** na pergunta (expressões de `consultas/ambitos.json` mais as da planilha, todas as palavras pelo radical, com as equivalências de `consultas/sinonimos.json` valendo pela expressão inteira e contígua; uma expressão de âmbito admite até 2 palavras alheias no meio, desde que não pertençam a outra expressão de âmbito contígua (`consultas/regras-busca.md`, regra 11); depois, as normas dos termos específicos de um termo geral digitado (`consultas/hierarquia.json`: a busca desce do geral para o específico, nunca sobe nem passa para os irmãos, salvo as exceções de `excecoes_sobe`); em cada nível, vem antes a que cobre mais palavras digitadas: para "loteamento em manancial", a norma com a expressão "loteamento manancial" passa à frente da que tem só "loteamento"), depois pela nota da norma. Nos primeiros lugares do grupo de topo (as de âmbito citado com a maior cobertura, ou a lista inteira se nenhuma tem âmbito citado), cada tipo tem o seu ranking: com decreto regulamentador (decreto com lei no campo `regulamenta`), IN e lei, 1º o decreto, 2º a IN, 3º a lei; só com lei e IN, 1º a lei e 2º a IN; sem nenhum dos três, as resoluções CONAMA e CEMA vêm primeiro; o resto segue a pontuação (decisão de Leo, 04/12/2026; o tipo vem do frontmatter, no `grupo` de `/sentido/config.json`) (pergunta × nome + súmula + âmbito). Entra a norma com âmbito citado, com peso de tag (`p·x` de 0,3 ou mais) ou achada pela busca por palavra; a que ficou fora do `topK` das normas recebe a nota exata pelo vetor guardado. Antes de buscar, a biblioteca chama `/api/especificar?q=`: se o digitado casa com termos do vocabulário, mostra "Especifique:" com até 15 termos de relação direta ou de sentido, e só busca com o termo escolhido ou com "Buscar como digitado" (`consultas/regras-busca.md`, regra 12). A busca é **híbrida**: a busca por palavra (FTS5, todos os termos, a mesma expressão da consulta simples) roda junto, e as duas listas de normas se juntam pela fusão de rankings recíprocos (RRF, k = 60), que substitui a nota como desempate depois do âmbito e da cobertura; as 10 primeiras normas da busca por palavra entram mesmo com nota de sentido baixa e trazem `por_palavra` (posição e ocorrências). Na busca por palavra, a súmula pesa muito mais que os dispositivos: a norma com todos os termos digitados na súmula (pelo radical) forma uma terceira lista no RRF, com peso 3 (`PESO_SUMULA`), entra no resultado (até 10, da súmula mais curta para a mais longa) e traz `por_palavra.na_sumula`. `sugestoes_pesquisa` traz o termo geral, os irmãos e os relacionados dos termos citados, mostrados como "Pesquisar também" e fora do resultado. As regras e as exceções decididas por Leo estão em `consultas/regras-busca.md`. `scripts/montar_biblioteca.py` junta uso, âmbitos e sinônimos em `/sentido/config.json`, que o Worker lê pelos `ASSETS`; mudar a planilha ou os âmbitos só vale depois do deploy, e o cron refaz o vetor das normas cujo âmbito mudou. Os filtros de tipo, esfera, ano e revogados valem para as normas (o de tipo de dispositivo não tem efeito neste modo); os textos vêm do D1 com os mesmos links das outras consultas. Os resultados aparecem como **sugestões**, num bloco separado; se nada passa das notas, a lista fica vazia e a busca entra nas lacunas (menos com `lacuna=0`, usado pela avaliação) — as notas nunca são afrouxadas para preencher a lista. Dentro de cada grupo, a ordem segue a **nota unificada**, `2 / (1 + exp(-p·x/2)) - 1` (fórmula de Leo, 31/12/2026), que junta a nota de sentido `x` e a **soma `p` dos pesos das tags** que o texto digitado cita (súmula ou nota verde 4, definição 3, tag 2, considerando 1; decisão de Leo, 30/12/2026, regra 15 de `consultas/regras-busca.md`), calculada na publicação por `scripts/pesos_tags.py`; norma com `p·x` menor que 0,3 (`CORTE_PRODUTO`) não aparece; as expressões equivalentes de cada tag ficam em `consultas/formas-tags.json`. Um cron do Worker mantém os vetores iguais ao D1: compara a assinatura de cada dispositivo com a tabela `vetores` e a de cada norma (slug, nome, súmula, situação, âmbito) com `vetores_normas`, e reindexa só o que mudou (até 2.000 dispositivos por rodada), inclusive depois de uma recarga do D1. Enquanto falta vetor para algum dispositivo ou norma (carga inicial ou recarga), ele roda a cada 2 min; com a carga completa, só a cada 10 min. Nesse período, busca por sentido sem resultado não entra nas lacunas, porque pode ser só falta de vetor. `/api/sentido-diagnostico?token=…&q=…` (token das lacunas) mostra os âmbitos citados, as 10 primeiras notas de normas (com o uso; `n=` até 50) e as 5 de dispositivos sem o corte, para calibrar as notas; com `esperadas=slug1,slug2`, dá a nota exata e a posição dessas normas, mesmo fora das primeiras. `python scripts/avaliar_sentido.py` mede a busca publicada contra `consultas/gabarito-sentido.csv` (posição da norma esperada, acerto@1, acerto@3, MRR, dispositivos esperados mostrados e o que não deveria aparecer). Com `--calibrar --token <token das lacunas>`, ele usa o diagnóstico para simular a nota mínima das normas de 0,50 a 0,66 (perguntas que acertariam, normas erradas que entrariam e perguntas vazias): serve só de estudo, porque a norma não tem mais nota de sentido mínima desde 31/12/2026.

**Calibração de termos** (levantamento de dados para os pesos, `consultas/regras-busca.md`, regra 10): aberta com `?calibrar=<token das lacunas>` (o token fica guardado no navegador; `?calibrar=sair` apaga), a biblioteca mostra depois de cada busca o painel "Calibrar termos", com uns 5 termos do vocabulário sorteados por faixa de semelhança (`GET /api/calibrar-termos?token=…&q=…`) e quatro botões por termo (equivalente, geral/específico, parecido, sem relação); o envio grava em `julgamentos_termos` (`POST`), e `GET /api/calibrar-termos.csv?token=…` exporta tudo. O vocabulário (âmbitos, equivalências, hierarquia e termos da CNAE, cerca de 800 termos) vai em `/sentido/config.json` (`vocabulario`), e o cron mantém os vetores em `vetores_termos` (8 bits por dimensão), 500 termos por rodada. As tabelas são criadas pelo próprio Worker (formato em `cloudflare/biblioteca/migracoes/2026-12-05-calibracao-termos.sql`).

Configuração feita uma vez, fora do deploy (o deploy falha sem os índices): `npx wrangler vectorize create legislacao-dispositivos --dimensions=1024 --metric=cosine` e `npx wrangler vectorize create legislacao-normas --dimensions=1024 --metric=cosine` (este sem índice de metadados: os filtros das normas ficam no D1); `npx wrangler vectorize create-metadata-index legislacao-dispositivos --property-name=revogado --type=number` e `--property-name=norma --type=string` (antes do primeiro vetor); migração `cloudflare/biblioteca/migracoes/2026-11-28-modo-sentido.sql` para gravar as lacunas do modo por sentido; token `CLOUDFLARE_API_TOKEN` do GitHub com permissão de Vectorize (edição) e Workers AI (leitura).

- O botão "Expandir tudo / Recolher artigos / Recolher tudo" guarda o estado no atributo `data-estado` do próprio botão, para continuar certo numa cópia salva pelo navegador ("Salvar como → Página completa", que grava o DOM já alterado). Cópias em MHTML ("Página da Web, arquivo único") não rodam scripts no Chrome: nelas só os títulos abrem e fecham.

- A página da norma traz o corpo e os anexos, na ordem da publicação. O texto de cada anexo em `normas/anexos/` (ligado pelo campo `norma_mae`) entra sob o título `ANEXO N {#anexoN}` da norma-mãe; a seção "Texto do anexo" é desfeita e a síntese e as notas do anexo ficam como subseções (IDs `anexoN-sintese`, `anexoN-notas-transcricao`). Links `[[arquivo-do-anexo#id]]` apontam para a página da norma-mãe. Todo título "ANEXO…" fica no nível da norma (ou sob o grupo "ANEXOS"), nunca dentro do último capítulo.
- Os arquivos Markdown continuam separados (o padrão de anexos não muda); a junção é só no HTML.
- Tabelas: as linhas `**…, Tabela T, linha M** {#…_tabT_linM} Coluna: valor | Coluna: valor` voltam a ser uma `<table>` com o formato da publicação: cabeçalho tirado das chaves (chave `Grupo — Sub` vira cabeçalho em níveis, com colspan), subcabeçalho quando só a primeira coluna muda de nome (ex.: PARÂMETROS → PARÂMETROS INORGÂNICOS), linhas que a conversão separou reunidas (mesmos valores nas colunas comuns), células iguais seguidas nas primeiras colunas mescladas, linha sem chaves (nota, item excluído) em largura inteira, `_tabT_cab` só usado se as linhas não trouxerem as colunas e `_tabT_obs` como linha final. Cada linha mantém o ID (no `<tr>` ou, se reunida, no `<td>`), então os links continuam chegando nela. Linhas de anexo comuns (`anexoN_linM`) não viram tabela.

- Ao abrir: só o título, a ementa e os índices do primeiro nível (títulos ou capítulos; sem capítulos, os artigos; seções editoriais como "Notas de transcrição" aparecem como índices à parte).
- Clicar num índice abre os índices ligados: capítulo → seções → artigos. Clicar num artigo abre tudo dele, já com os textos: caput, parágrafos, incisos, alíneas e itens. Nas NRs, os itens numerados seguem a numeração (13.1.3 → 13.1.3.1). Linhas de anexo aparecem direto ao abrir o anexo.
- Cada artigo tem o seletor "Abrir até:": "Índices" fecha os dispositivos e deixa só os índices; os botões seguintes abrem o texto até aquele nível (ex.: "incisos e §§", "alíneas"). Os dispositivos continuam abrindo e fechando um a um.
- Botão: "Expandir tudo" → "Recolher artigos" (só os índices de artigos, com a estrutura aberta) → "Recolher tudo" (volta aos capítulos).
- `pagina.html#art3_cpt_inc7` abre o caminho até o dispositivo e o destaca; os links `[[norma#id]]` viram links entre as páginas, e norma fora da base fica sublinhada em pontilhado.

A hierarquia sai dos cabeçalhos e dos IDs LexML, então nada muda no padrão das normas. **Depois de incluir ou alterar uma norma, rode o script e faça commit de `html/` junto.**

## Consulta e auditoria de recuperação

- [Prompt do agente (v2)](consultas/prompt-agente.md): fonte exclusiva, matriz temática, datas, condições, ressalvas e resposta A–E. A seção 3.1 traz a diretriz de prevalência do limite mais restritivo para parâmetros de controle ambiental (menor limite superior, maior limite inferior), com definição, procedimento e exemplo.
- [Mapa de cobertura e comandos](consultas/cobertura.md): famílias setoriais, temas transversais e limites do acervo.
- [Auditoria de 2026-10-05](docs/auditoria/2026-10-05.md): método, evidências, lacunas e mudanças.
- `python scripts/consultar.py 'renovacao pgrss' --limite 0`: candidatos locais com IDs, contexto, metadados, referências de entrada/saída e links por commit/linha. Não determina aplicabilidade.
- `python scripts/consultar.py --inventario`: distingue normas, anexos, comentários e referências pendentes.
- `python scripts/auditar_consultas.py`: executa 22 cenários curados de recuperação; retorna erro se faltar evidência esperada.
- `python -m unittest discover -s testes -v`: testes de regressão dos filtros, contexto, unidades, links e validação.

Ao alterar scripts ou o protocolo de consulta, rode os três comandos de validação/teste, além de revisar o diff. `--historico` revela redações antigas, sem calcular vigência por data; `--interpretativo` recupera notas/sínteses/comentários separados. Revogação tácita e divergências jurídicas permanecem questões para revisão, não transformações automáticas do corpus.

## Site de busca (removido)

O site de busca do GitHub Pages (`site/index.html`, `site/motor.js`, assistente e revisão funcional), o `scripts/gerar_site.py` e a API `cloudflare/legislacao-ambiental-api` (usada pelo iatreports) foram removidos em 2026-11-15, junto com as tags dos dispositivos que a busca pontuava. A consulta passa a ser feita na biblioteca (`site/biblioteca.html`, publicada no Cloudflare pelo `implantar-biblioteca.yml`) e nas páginas HTML. `consultas/ambitos.json`, `sinonimos.json` e `gatilhos.json` ficaram no repositório, sem consumidor publicado.

## Proposta de organização das tags (em revisão)

A proposta de taxonomia facetada está em `consultas/taxonomia-tags.proposta.json`,
com [relatório, cobertura e limitações](auditorias/tags-2026-11-07/relatorio.md).
Ela não é consumida pelo motor atual. Grupos são ramos de navegação; `pai` representa
termo mais amplo e `aliases` normaliza grafias equivalentes. A classificação das
ocorrências continua exigindo leitura do dispositivo e de seu contexto.
Valide a consistência da proposta com `python scripts/auditar_taxonomia_tags.py`.

A [continuidade da revisão semântica](auditorias/tags-2026-11-07/continuidade-2026-11-08.md)
registra decisões e pendências. `python scripts/integrar_revisao_tags.py` confere as
decisões contra os arquivos atuais e gera um grafo de revisão compatível com o
formato de extração do Graphify. `--tag TAG --limite 5` recupera só os dispositivos
relevantes do grafo; identidade textual nunca aplica uma decisão automaticamente.
