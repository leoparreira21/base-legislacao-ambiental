# Planilhas da busca por sentido

Três planilhas para aproximar a busca por sentido do jeito como a base é consultada. Abrem no Excel (UTF-8, separador `;`). Vieram pré-preenchidas em 30/11/2026 e foram aceitas por Leo sem mudanças. Salve sempre como CSV com `;`, sem mudar a ordem nem o nome das colunas.

Em uso: `uso-normas.csv` (colunas `uso` e `ambito`), lida pelo Worker por meio de `scripts/montar_biblioteca.py` (vale depois do deploy), e `gabarito-sentido.csv`, lida por `scripts/avaliar_sentido.py`. `termos.csv` ainda não é usada: entra quando houver `sentido_na_base` preenchido.

## 1. `uso-normas.csv`: como cada norma é consultada

Uma linha por norma (853).

| Coluna | O que pôr |
|---|---|
| `uso` | `norma`: o resultado é a norma inteira (IN do IAT, CONAMA de atividade específica). `dispositivo`: o resultado é o dispositivo (políticas nacionais e estaduais, CONAMA de efluentes, normas gerais). `ambos`: quando as duas formas fazem sentido. |
| `ambito` | Expressões do tema da norma, separadas por `\|`, sem acento. É o mesmo campo de `ambitos.json`. Só para `uso` = `norma` ou `ambos`. |
| `observacao` | Livre. |

As colunas `slug`, `nome`, `tipo`, `esfera`, `situacao` e `ementa` vêm do frontmatter e não precisam de revisão. A sugestão inicial foi esta: `norma` para as 152 de `ambitos.json` e `dispositivo` para as demais (`motivo_da_sugestao` diz qual regra valeu). As setoriais vêm primeiro na planilha.

## 2. `termos.csv`: sentido dos termos

Uma linha por termo. As duas primeiras (`empreendimento` e `atividade`) são as que Leo citou. As demais são os termos definidos em duas normas ou mais da base (há 495 nessa situação; vão os 150 mais frequentes), porque é aí que o sentido pode variar de uma norma para outra.

| Coluna | O que pôr |
|---|---|
| `sentido_na_base` | O sentido que vocês usam, numa frase. Vazio = o termo fica fora da regra. |
| `mesmo_sentido` | Termos que devem ser tratados como iguais, separados por `\|`. |
| `nao_confundir_com` | Termos parecidos, mas de sentido diferente, separados por `\|`. A busca vai separar os dois em vez de aproximá-los. |

As colunas `normas_que_definem`, `fontes` e `exemplo_de_definicao_ou_termos_compostos` são de consulta: onde o termo está definido na base (`slug#id`, até 8) e a primeira definição encontrada. Nas duas primeiras linhas, a última coluna lista os termos compostos encontrados ("empreendimento de irrigação", "atividade de baixo risco ambiental"...). A extração é automática (dispositivos no formato "termo: definição"): pode ter falhas e não pega definições escritas de outro jeito. Pode apagar linhas que não interessam e acrescentar termos novos.

## 3. `gabarito-sentido.csv`: perguntas e respostas esperadas

É o que mede se a busca melhorou e calibra os pesos. Cerca de 30 perguntas bastam para os pesos da nota; para uma matriz aprendida são necessárias 150 a 300.

| Coluna | O que pôr |
|---|---|
| `pergunta` | Como vocês digitariam na busca, com as próprias palavras. |
| `normas_esperadas` | Slugs das normas que devem aparecer, na ordem desejada, separados por `;`. |
| `dispositivos_esperados` | `slug#id` dos dispositivos esperados em normas gerais, separados por `;`. |
| `nao_deveria_aparecer` | Slugs ou `slug#id` que seriam erro, separados por `;`. |
| `observacao` | Livre. |

As três primeiras linhas vêm dos testes de 29/11/2026 e da lacuna gravada no D1 (as duas últimas estão sem resposta esperada). As demais vêm de `casos-auditoria.json`, com os esperados repartidos pela sugestão de `uso-normas.csv`. Nelas, a pergunta é a consulta por palavra da auditoria, curta demais para a busca por sentido: vale reescrever como pergunta. As 10 perguntas da calibração de 29/11/2026 não ficaram registradas no repositório; se você as tiver, acrescente.
