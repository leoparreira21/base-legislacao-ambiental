# Regras da busca por sentido

Decisões de Leo sobre como a busca por sentido deve responder. Cada decisão é **regra geral** ou **exceção**. Ao receber uma decisão nova, compare-a primeiro com as regras gerais: se contrariar uma delas, pergunte a Leo se é uma regra nova (que substitui a antiga) ou uma exceção, e registre aqui. Os arquivos citados são os que implementam a regra.

## Regras gerais

1. **Relações entre termos** (05/12/2026). Os termos se relacionam de três formas, declaradas por Leo (o vetor não distingue uma da outra):
   - **Equivalência**: mesmo valor semântico; um termo vale pelo outro, com o mesmo peso, nos dois sentidos, e sempre pela expressão inteira ("resíduo perigoso" = "resíduo classe 1"; "loteamento" = "desmembramento" = "parcelamento do solo"; siglas como LO = licença de operação; "licença" = "licenciamento", confirmado por Leo em 05/12/2026). Arquivo: `sinonimos.json`.
   - **Hierarquia** (termo geral → termos específicos): a busca **desce**. Quem digita o termo geral recebe as normas dele e, abaixo, as dos específicos ("insumo agrícola" → agrotóxico, fertilizante, grãos). Quem digita um termo específico **não** recebe as normas do termo geral nem as dos irmãos (agrotóxico não traz fertilizante): eles aparecem só como **sugestão de pesquisa**. Arquivo: `hierarquia.json` (`termos_gerais`).
   - **Relacionados**: termos associados, que aparecem só como sugestão de pesquisa ("manancial" → abastecimento público). Arquivo: `hierarquia.json` (`relacionados`).
2. **Sinônimo não é subtipo** (05/12/2026). Exemplos ou subtipos de um termo nunca entram como equivalência ("depósito rural" não equivale a agrotóxico, fertilizante ou grãos; esses três também não equivalem entre si). Termo composto genérico vale pelas suas palavras ("depósito" e "rural").
3. **Norma setorial só com o termo do setor** (01/12/2026). A norma de um tema específico entra quando a pergunta cita o tema; com o tema e outro termo, ela vem antes da norma só do outro termo ("loteamento em manancial" → IN IAT 29/2026 em 1º; "loteamento" sozinho não traz a IN 29). Implementação: expressões compostas no âmbito e ordem pela cobertura das palavras digitadas. Arquivos: `ambitos.json`, `worker.mjs`.
4. **Primeiros lugares por tipo de norma** (04/12/2026). No grupo de normas que mais casam com a pergunta, cada tipo tem o seu ranking: com decreto regulamentador, IN e lei, 1º o decreto, 2º a IN, 3º a lei; só com lei e IN, 1º a lei e 2º a IN; sem nenhum dos três, as resoluções CONAMA e CEMA primeiro. O resto segue a pontuação. Instrução normativa vem antes da norma geral (CONAMA 430/2011 diante da IN 65/2025). Arquivo: `worker.mjs` (`primeirosPorTipo`).
5. **Nota mínima** (01/12/2026). `NOTA_MINIMA_NORMA` fica em 0,65: a calibração mostrou que nenhum corte melhora os acertos; a alavanca é o âmbito.
6. **Revogação da norma principal extingue as que só a alteram ou re-ratificam** (01/12/2026), caso a caso, com decisão de Leo (CEMA 72/2009 com a CEMA 70/2009).
7. **Termos de atividades raras: CNAE** (01/12/2026). Para atividade que o IAT raramente analisa, os termos vêm da subclasse da CNAE (CONCLA/IBGE), guardada em `cnae.json`.
8. **"Rede pública"** (04/12/2026) é termo geral de rede de esgoto, rede de abastecimento de água e rede elétrica.
9. **Busca híbrida** (05/12/2026). A busca por sentido soma a busca por palavra (todos os termos digitados, como a consulta simples). As duas listas de normas se juntam pela fusão de rankings recíprocos (RRF, k = 60): a norma que está bem colocada nas duas sobe; as 10 primeiras da busca por palavra entram no resultado mesmo com nota de sentido baixa (resolve termos técnicos de uma palavra, como "sumidouro"). As regras 1, 3 e 4 continuam valendo por cima: o RRF só substitui a nota como critério de desempate. Sem aprendizado de máquina por enquanto. Arquivo: `worker.mjs` (`fusaoHibrida`).

## Exceções

1. **Exames complementares** (01/12/2026; exceção à regra 1). A busca por "exames complementares" (CNAE 8630-5/02) e pelos descritores da subclasse **sobe** para "serviço de saúde" e traz, nesta ordem, Portaria IAP 26/2006, RDC 222/2018, SEMA/SESA 2/2005 e NR-32. Arquivo: `hierarquia.json` (`excecoes_sobe`).
2. **Loteamento, desmembramento e parcelamento do solo** (01 e 04/12/2026). As cinco normas (Lei 6.766/1979, Lei Estadual 15.616/2007, IN IAT 7/2026, SEDEST 30/2022, IN IAT 21/2025) têm de aparecer; a ordem segue a regra 4. A IN IAT 7/2026 tem "loteamento" no âmbito mesmo sem a palavra no texto.
