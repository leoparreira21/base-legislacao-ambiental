# IN Ibama 9/2021 — revisão da transcrição

Linha 265 da planilha. Assinatura em 20/07/2021. Publicação no DOU nº 138, de 23/07/2021, Seção 1, páginas 83–84. O art. 28 fixa a entrada em vigor em 02/08/2021.

- [Recorte do DOU hospedado pelo Ibama](https://www.gov.br/ibama/pt-br/phocadownload/residuos/2021-07-29-Publicacao_10452755_IN-9-20-julho-2021.pdf). O PDF de duas páginas tem SHA-256 `17076cc7706a76b5aec8bb26a8c54c7403de647554e4023737493f11e1ca5977`.
- [Página do Ibama sobre pneumáticos inservíveis](https://www.gov.br/ibama/pt-br/assuntos/emissoes-e-residuos/residuos/pneumaticos-inserviveis)
- [Página do Ibama sobre o Relatório de Pneumáticos](https://www.gov.br/ibama/pt-br/servicos/relatorios/pneumaticos)

As imagens confirmam o início da IN 9 na coluna direita da p. 83 e seu término na coluna esquerda da p. 84, com a assinatura de Jônatas Souza da Trindade. A IN tem 28 artigos, 6 capítulos e uma fórmula no art. 8º, sem tabela ou anexo no recorte. A fórmula aparece com `* 0.70`. As definições de Peso a e Peso b fecham a p. 83 e as de Peso c e Peso d abrem a p. 84. É preciso unir a continuação no Markdown e preservar o ponto decimal da publicação. O ponto após o ordinal em “Art. 9º.” está impresso na p. 84.

Classificação mista, pelos comandos próprios sobre coleta, destinação, controle e declarações de pneumáticos (por exemplo, arts. 2º, 5º, 6º e 17), além da revogação expressa no art. 27. A referência revogada é a IN nº 1, de 18/03/2010. A fila usa `instrucao-normativa-ibama-1-2010` para uma instrução de 14/09/2010 referente à SEMACE. A divergência de datas impede aplicar a revogação ao registro da fila sem resolver a identidade. A IN 9 disciplina procedimentos de cumprimento da Resolução CONAMA 416/2009, que já está na base.

## Correções feitas

| # | Onde | Problema | Causa | Evidência | Correção |
| --- | --- | --- | --- | --- | --- |
| 1 | Topo | Primeira linha do preâmbulo anexada à epígrafe | `estruturar.py` | DOU, p. 83, coluna direita | Epígrafe e preâmbulo separados |
| 2 | Art. 8º | Fórmula colada ao caput e últimas definições na mesma linha | `estruturar.py` | DOU, p. 83, coluna direita e p. 84, coluna esquerda | Isoladas a fórmula e as quatro definições na ordem da publicação |

## Erros ou particularidades do original mantidos

- O ponto grafado em “Art. 9º.” foi preservado com o ID `art9`. A remissão do art. 21 à meta descrita no art. 9º foi preservada. O cálculo aparece no art. 8º.

## Resultado da revisão

- `corrigir.py` aplicou duas trocas exatas. O cotejo integral dos tokens do recorte da matéria contra o Markdown limpo registrou 2.060 tokens idênticos. A fórmula foi conferida nas pp. 83–84, inclusive o ponto decimal de `0.70` e a ordem dos pesos a, b, c e d.
- Ementa de referência no art. 1º. Não há súmula separada no DOU. O preâmbulo com os fundamentos legais e o processo foi mantido por inteiro. Corrigidos no manifesto a referência de origem e o assunto da linha 265.
- A IN revogada pelo art. 27 permanece fora do acervo. Seu número não autoriza atualizar o registro da fila identificado com outra data. Incluída relação recíproca na Resolução CONAMA 416/2009.
- Uso `norma`, com âmbito de pneus inservíveis, fabricação e importação de pneus. O normalizador confirmou as seis tags como existentes.
