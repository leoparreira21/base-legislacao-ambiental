# Revisão – Decreto nº 9.640, de 27 de dezembro de 2018

Planilha linha 804 · assinatura 27/12/2018 · publicação e vigência 28/12/2018 (art. 31) · versão original · papel **diretora**. Regulamenta procedimentos de emissão, registro, transferência, uso e cancelamento da CRA, com comandos próprios. O ano `20218` no registro da planilha diverge da epígrafe oficial.

## Fontes

- [Publicação integral reproduzida pela Câmara](https://www2.camara.leg.br/legin/fed/decret/2018/decreto-9640-27-dezembro-2018-787547-publicacaooriginal-157123-pe.html) (SHA-256 `2f1fdcf019ad7da559a00943038cb712938d892be42f62bd623666948a59fc69`).
- [DOU nº 249, Seção 1, p. 10](https://pesquisa.in.gov.br/imprensa/servlet/INPDFViewer?captchafield=firstAccess&data=28%2F12%2F2018&jornal=515&pagina=10) e [p. 11](https://pesquisa.in.gov.br/imprensa/servlet/INPDFViewer?captchafield=firstAccess&data=28%2F12%2F2018&jornal=515&pagina=11).
- [Ficha da Câmara](https://www2.camara.leg.br/legin/fed/decret/2018/decreto-9640-27-dezembro-2018-787547-norma-pe.html), sem registro de revogação expressa.

## Correções feitas

Uma troca exata restituiu a linha separada da fórmula “DECRETA:”, visível na p. 10 do DOU. O cotejo comparou a publicação integral em HTML com o [Markdown limpo e revisado](decreto-federal-9640-2018.revisado.md), inclusive a sequência dos 31 artigos, 48 parágrafos e 75 incisos. Não há anexo, tabela ou fórmula. O `checar.py` original registrou zero erros, suspeitas e informações de formato.

As duas páginas disponíveis do DOU foram lidas visualmente e por coluna até o caput do art. 24. As diferenças de extração desse trecho foram cabeçalhos e numeração de página. A consulta à página seguinte do DOU retornou HTML de verificação. Do parágrafo único do art. 24 ao art. 31, a conferência documental foi feita contra a reprodução oficial integral da Câmara.

## Conversão à base

O `md_para_base.py --conferir` encontrou apenas a adição editorial de “Federal” na epígrafe. O Código Florestal recebeu a relação recíproca `regulamentado_por`, sem alteração de dispositivos. Uso `norma`, com âmbito setorial de CRA e compensação de reserva legal. As seis tags de assunto já constavam da base. Nenhuma correção de erro do ato publicado.

Validação de 2.246 documentos com 0 erros e 1.518 avisos. Página HTML gerada com 188 IDs verificados e classificação ambiental no catálogo local. Os IDs do Código Florestal foram preservados.
