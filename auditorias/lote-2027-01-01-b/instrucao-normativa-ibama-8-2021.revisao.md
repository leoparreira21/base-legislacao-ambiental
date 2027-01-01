# IN Ibama 8/2021 — revisão da transcrição

Linha 264 da planilha. Assinatura em 20/07/2021. Publicação no DOU nº 138, de 23/07/2021, Seção 1, página 83. O art. 8º fixa a entrada em vigor em 02/08/2021.

- [Página da matéria no DOU](https://www.in.gov.br/en/web/dou/-/instrucao-normativa-n-8-de-20-de-julho-de-2021-333770756)
- [Recorte do DOU hospedado pelo Ibama, página 83](https://www.gov.br/ibama/pt-br/phocadownload/residuos/2021-07-29-Publicacao_10452755_IN-9-20-julho-2021.pdf#page=1). Embora o nome do arquivo mencione a IN 9, a página reproduz integralmente a IN 8. O PDF de duas páginas tem SHA-256 `17076cc7706a76b5aec8bb26a8c54c7403de647554e4023737493f11e1ca5977`.
- [Cadastro do Ibama, com situação “Em vigor” e relação de revogação](https://www.ibama.gov.br/component/legislacao/?force=1&legislacao=138771&view=legislacao)

Na imagem, a IN começa na metade inferior da coluna esquerda. A coluna direita contém, antes da IN 9, o § 3º do art. 4º e os arts. 5º–8º, seguidos da assinatura de Jônatas Souza da Trindade. O recorte tem 8 artigos e não traz anexo, tabela ou fórmula no texto da IN 8. A extração com `pdftotext -layout` coloca as duas colunas lado a lado. O cotejo deverá respeitar a ordem de leitura da página e conservar as remissões tal como publicadas. No art. 5º, a remissão ao art. 3º está assim no original, enquanto as hipóteses de obrigatoriedade constam do art. 4º.

Classificação mista, pelos comandos de autorização e exceção nos arts. 4º–6º e pela revogação expressa da IN Ibama 24/2019 no art. 7º. A IN 24/2019 está descartada na fila e seu registro foi preservado. O Decreto Federal 10.240/2020 e a IN Ibama 5/2012 são referências a conferir na integração, respectivamente pela regulamentação do art. 8º, I, “g”, e pela remissão no parágrafo único do art. 1º.

## Correções feitas

| # | Onde | Problema | Causa | Evidência | Correção |
| --- | --- | --- | --- | --- | --- |
| 1 | Topo | Primeira linha do preâmbulo anexada à epígrafe | `estruturar.py` | DOU, p. 83, coluna esquerda | Epígrafe e preâmbulo separados |
| 2 | Art. 2º | Remissão ao art. 3º do Decreto virou artigo duplicado | `estruturar.py` | DOU, p. 83, linha de continuação sem recuo | Remissão reintegrada ao art. 2º |

## Erros do original mantidos

- Art. 5º, caput. A remissão impressa é ao art. 3º, que define termos. As hipóteses de obrigatoriedade aparecem no art. 4º. Conservados texto e ID de destino conforme publicados.

## Resultado da revisão

- Ementa de referência no art. 1º. A publicação não tem súmula separada. O preâmbulo contém fundamentos legais e foi mantido por inteiro.
- `corrigir.py` aplicou duas trocas exatas. A conferência integral dos tokens do recorte da matéria contra o Markdown limpo registrou 779 tokens idênticos, sem substituições; a conferência dos dispositivos após a inclusão de rótulos e links registrou 21 blocos idênticos e 31 IDs distintos.
- Conferência do PDF hospedado pelo Ibama, p. 83 nas duas colunas. A busca inicial não localizou retificação. A IN Ibama 24/2019 está fora do acervo e foi preservado seu descarte anterior. Incluída relação recíproca no Decreto 10.240/2020.
- Uso `norma`, com âmbito de transporte interestadual de resíduos ou rejeitos eletroeletrônicos. O normalizador confirmou as nove tags como existentes.
