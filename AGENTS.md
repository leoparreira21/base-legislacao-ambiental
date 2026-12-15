# Instruções para o agente (Codex e outros)

As regras da base estão em `CLAUDE.md`, que vale para qualquer agente, não só para o Claude. Leia e siga integralmente, nesta ordem: `CLAUDE.md`, `README.md` e `licoes.md`. Este arquivo só acrescenta o que é próprio do trabalho em paralelo.

## Trabalho em lotes (fila de inclusão)

A fila está em `fila/fila.csv` (seção "Fila de inclusão" do README). Para não haver dois agentes no mesmo item, a fila está dividida assim:

| Agente | Itens | Nome do lote |
|---|---|---|
| Claude | `fonte=sia`, decretos e leis estaduais (`decreto-estadual`, `lei-estadual`) | `sia-NNN` |
| Codex | `fonte=sia`, resoluções SEMA, portarias IAP e portarias IAT (`resolucao-sema`, `portaria-iap`, `portaria-iat`) | `cx-NNN` |

Pegue os itens `pendente` da sua faixa, pela ordem de `prioridade` (1 primeiro) e depois pela ordem da fila. Lotes de 15 a 20 normas.

## Fluxo de um lote do SIA

1. Converter: `SIA_CACHE=<pasta temporária> python scripts/conversor_sia/sia.py <arquivos> [--forcar]`. Cada norma gera `normas/<arquivo>.md` e um relatório em `$SIA_CACHE/<arquivo>.log.txt`. Para leis, leis complementares e decretos estaduais, usar `scripts/conversor_sia/portal.py` (mesmos argumentos), que pega o texto compilado do portal legislacao.pr.gov.br.
2. Ler o relatório de cada norma: palavras ausentes, parágrafos sem marcador, IDs duplicados, ementa do cadastro, revogação/alteração detectada, anexos citados.
3. Corrigir no conversor o que for defeito geral do SIA (vale para os próximos lotes). Corrigir à mão só o que for próprio da norma.
4. As edições manuais do lote (tags, remissões erradas, tabelas, compilação de alteração, linhas de `consultas/uso-normas.csv` e `consultas/ambitos.json`) vão num script `scripts/conversor_sia/pos/<lote>.py`, no modelo de `pos/sia_003.py`, para poder reconverter sem perder a revisão. Depois de editar, não rodar o conversor de novo com `--forcar` sem rodar esse script em seguida.
5. Conferir os alvos de link do lote: `[[slug` que não existe na base pode ser remissão errada no próprio original (ano ou número), ou esfera errada (federal × estadual). Registrar o erro do original nas "Notas de transcrição".
6. Alteração ou revogação de norma que já está na base: compilar na norma afetada (seção "Alterações e revogações" do README). Revogação de norma ainda pendente na fila: marcá-la `descartada`, com o revogador em `obs`.
7. Marcar a fila: `python -c "import sys; sys.path.insert(0,'scripts/conversor_sia'); import sia; sia.marcar({...}, 'convertida', '<lote>', responsavel='codex')"`. Mexer só nas linhas da sua faixa.
8. `python scripts/validar.py` com 0 erros. `python scripts/gerar_html.py` e manter no commit só as páginas das normas do lote, das que as citam e `html/catalogo.js` (restaurar as outras com `git checkout --`, ver `licoes.md`).
9. Registrar em `licoes.md` o que mudou no conversor ou o atrito encontrado.
10. Entregar com um resumo para o Leo: normas incluídas e pontos a conferir (revogação tácita, remissões erradas, anexos ausentes, ementas truncadas, tags novas).

## Conflitos entre ramos

Claude e Codex trabalham em ramos separados. Ao juntar com o `main`:
- `html/catalogo.js` e `tags.md`: não resolver à mão; regerar com `python scripts/gerar_html.py` e `python scripts/validar.py --tags`.
- `consultas/uso-normas.csv`, `consultas/ambitos.json` e `fila/fila.csv`: manter as linhas dos dois lados.

## Rede

O conversor baixa as páginas de `celepar7.pr.gov.br` (SIA). O ambiente precisa de acesso à internet para esse domínio.
