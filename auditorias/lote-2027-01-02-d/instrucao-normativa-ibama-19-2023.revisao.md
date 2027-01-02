# Revisão — Instrução Normativa Ibama nº 19, de 2 de junho de 2023

Linha 978 da planilha federal. A assinatura em 02/06/2023 corrige a data de 12/05/2023 na planilha. Publicação em 07/06/2023, DOU nº 108, Seção 1, p. 135 e seguintes. O art. 143 estabelece a entrada em vigor na data da publicação. O Ibama referencia a IN como regulamento do processo de apuração. A busca por alterações e retificações específicas não localizou ato modificador. [Publicação integral em HTML no DOU](https://www.in.gov.br/web/dou/-/instrucao-normativa-n-19-de-2-de-junho-de-2023-488485031) [Edição certificada, p. 135](https://pesquisa.in.gov.br/imprensa/servlet/INPDFViewer?captchafield=firstAccess&data=07%2F06%2F2023&jornal=515&pagina=135) [Ibama](https://www.gov.br/ibama/pt-br/assuntos/processo-sancionador-ambiental/informacoes-gerais)

## Fonte e revisão

A impressão do HTML oficial tem 32 páginas e SHA-256 `921bfe57cedccda1dab05f800c58592468616ab22062e22610276678be8cfcd9`. Foram usados os originais da primeira skill para extração e estrutura, e `checar.py`, `localizar.py` e `corrigir.py` na revisão do [Markdown intermediário](revisados/instrucao-normativa-ibama-19-2023.md). A segunda leitura por tokens conferiu 14.998 palavras do corpo tal como extraído, com zero diferenças após retirar a marcação e normalizar espaços. As imagens da impressão nas pp. 31–32 foram lidas para conferir os quatro quadros e a disposição da nota do Quadro 1. A conferência visual da edição certificada foi limitada à página inicial disponível. [Impressão do DOU em PDF, pp. 31–32](https://supremoambiental.com.br/wp-content/uploads/2023/06/instruo-normativa-n-19-ibama-2023-regulamenta-o-processo-administrativo.pdf#page=31)

## Correções feitas

| Onde | Problema | Causa | Evidência | Correção |
|---|---|---|---|---|
| Art. 46, § 10 | A primeira palavra entrou no indexador | estruturação automática | Impressão, p. 14 | Separados o rótulo § 10 e a palavra O |
| Anexo I | Assinatura incorporada ao título, quadros com legendas mescladas e linhas de indicadores fundidas | montagem de tabelas e segmentação da estrutura | Impressão, pp. 30–32 | Retirada a assinatura, restaurados os títulos e o Quadro 1 em 11 linhas, conferidos os cinco níveis de cada um dos Quadros 2 a 4 |

## Erros do original e avisos

- Os arts. 40 e 85 repetem os rótulos IV e III, respectivamente. A impressão e a versão HTML do DOU mantêm o mesmo texto. A revisão conservou os rótulos; a integração atribuiu IDs distintos aos incisos de demolição e critérios de fixação da multa.
- O revisor apontou 1 erro, 28 suspeitas e 65 informações no Markdown intermediário. O erro remanescente é o inciso III duplicado no original. As suspeitas são de ordem de leitura dos quadros na extração linear, dez células efetivamente vazias no Quadro 1, diferença de grafia entre coautoras e co-autoras e a sequência original do art. 40. Nenhum percentual foi alterado.
- A remissão à Lei nº 7.802/1989 está no original. Foi preservada com nota editorial sobre sua revogação pelo art. 65, I, da Lei nº 14.785/2023. [Lei nº 14.785/2023](https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/lei/l14785.htm)

## Integração

Diretora. Regulamenta a apuração de infrações pelo Ibama com 143 artigos, 221 parágrafos, 267 incisos, 45 alíneas e anexo normativo com quatro quadros e 26 linhas. O Decreto nº 6.514/2008 recebeu a relação recíproca de regulamentação. Uso `dispositivo` por se tratar de processo sancionador transversal, com nota verde de âmbito. As 19 tags aprovadas na revisão especializada já existiam no vocabulário.

`python scripts/validar.py` retornou 0 erros e 1.518 avisos, incluindo as 10 referências sem arquivo de destino agrupadas em um aviso desta norma. A classificação e as relações foram conferidas a partir dos dispositivos publicados.

A geração local do HTML confirmou quatro tabelas e a presença das âncoras dos dispositivos repetidos. A comparação final identificou a sigla introduzida na epígrafe e a repetição dos cabeçalhos longos nas linhas dos quadros. `--afetados` não encontrou remissões a dispositivos revogados ou alterados da IN.
