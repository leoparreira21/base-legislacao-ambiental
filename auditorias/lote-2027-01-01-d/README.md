# Lote D da planilha federal

A triagem partiu de `2dfff6bbc68aed5d9c8bbf291722d5a2cbe70267`, referência de `origin/main` conferida em 01/01/2027. Os 17 slugs constam como pendentes na fila e estão ausentes de `normas/` e `normas/auxiliares/`.

O [manifesto](manifesto.csv) registra as linhas da planilha em ordem de prioridade, as fontes localizadas, os vínculos a verificar e as lacunas. A classificação dos dois casos iniciais é preliminar. Datas vazias e fontes em branco indicam dados ainda por conferir. A situação da fila foi preservada.

## Acesso às skills

1. O plugin `@norma-para-markdown` (`Plugin_2a5151b4a59881918cbce27950c3f986`) não apareceu entre as ferramentas, skills ou candidatos à instalação desta sessão.
2. A skill `$revisar-norma-markdown` (`skill://user/6b1cdc1ceadc8191bed0f729ed0df6f9/revisar-norma-markdown`) retornou `skill package is not available` e não foi localizada na instalação nem no repositório.
3. A cópia do plugin `@base-legislacao` (`Plugin_e050b88474d08191a903e130aff23d01`) também está indisponível como pacote remoto. As instruções correspondentes foram lidas em `.agents/skills/base-legislacao/SKILL.md`. A integração depende das etapas anteriores.

O repasse posterior em cinco mensagens disponibilizou as três skills para o fluxo de trabalho. A linha 977 tem revisão e incorporação completas. A linha 978 está em revisão. Até esta etapa, foi incorporada uma diretora e atualizada a relação recíproca no Decreto nº 6.514/2008. Nenhuma reserva foi usada.

O comando `python scripts/validar.py` na base de partida retornou 2.226 documentos, 0 erros e 1.501 avisos.
