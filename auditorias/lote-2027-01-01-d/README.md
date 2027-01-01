# Lote D da planilha federal

A triagem partiu de `2dfff6bbc68aed5d9c8bbf291722d5a2cbe70267`, referência de `origin/main` conferida em 01/01/2027. Os 17 slugs constam como pendentes na fila e estão ausentes de `normas/` e `normas/auxiliares/`.

O [manifesto](manifesto.csv) registra as linhas da planilha em ordem de prioridade, as fontes localizadas, os vínculos a verificar e as lacunas. A classificação dos dois casos iniciais é preliminar. Datas vazias e fontes em branco indicam dados ainda por conferir. A situação da fila foi preservada.

## Etapas pendentes

1. O plugin `@norma-para-markdown` (`Plugin_2a5151b4a59881918cbce27950c3f986`) não apareceu entre as ferramentas, skills ou candidatos à instalação desta sessão.
2. A skill `$revisar-norma-markdown` (`skill://user/6b1cdc1ceadc8191bed0f729ed0df6f9/revisar-norma-markdown`) retornou `skill package is not available` e não foi localizada na instalação nem no repositório.
3. A cópia do plugin `@base-legislacao` (`Plugin_e050b88474d08191a903e130aff23d01`) também está indisponível como pacote remoto. As instruções correspondentes foram lidas em `.agents/skills/base-legislacao/SKILL.md`. A integração depende das etapas anteriores.

Os relatórios das linhas 977 e 978 são checkpoints de fonte e identidade. O cotejo integral da transcrição e a classificação definitiva seguem pendentes. Total incorporado: 0 diretoras, 0 mistas, 0 auxiliares. Atos existentes alterados: 0. Reservas usadas: 0.

O comando `python scripts/validar.py` na base de partida retornou 2.226 documentos, 0 erros e 1.501 avisos.
