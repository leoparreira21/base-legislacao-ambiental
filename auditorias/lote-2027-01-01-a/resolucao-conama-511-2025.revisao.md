# Revisão – Resolução CONAMA nº 511, de 19 de dezembro de 2025

Entrada em Markdown limpo da [reprodução do CONAMA, três páginas](https://conama.mma.gov.br/?id=846&option=com_sisconama&task=arquivo.download). Cotejo com a edição nº 244 do DOU, Seção 1, de 23/12/2025, [p. 242](https://pesquisa.in.gov.br/imprensa/servlet/INPDFViewer?captchafield=firstAccess&data=23%2F12%2F2025&jornal=515&pagina=242) e [p. 243](https://pesquisa.in.gov.br/imprensa/servlet/INPDFViewer?captchafield=firstAccess&data=23%2F12%2F2025&jornal=515&pagina=243). Resultado: duas correções de extração e nenhuma perda depois das correções.

| Onde | Problema | Causa | Evidência | Correção |
|---|---|---|---|---|
| Art. 5º, V | O rótulo foi separado e se tornou título | Quebra de linha desde a extração da reprodução | A imagem da p. 243 mostra um só inciso, com recuo igual ao dos demais | Reunidos rótulo, separador e conteúdo |
| Depois do art. 8º | Assinatura e aviso incorporados ao rascunho | `estruturar.py` classificou o nome em caixa alta como cabeçalho | A p. 243 traz a assinatura após o artigo final. O aviso pertence à reprodução | Removidos os dois elementos em correção exata |

As imagens certificadas confirmam a ordem das colunas e a transição entre o art. 3º, XX, na p. 242, e o inciso XXI no início da p. 243. Das colunas recortadas, retiraram-se os atos vizinhos, a paginação e os elementos editoriais do DOU. O texto corrido da resolução contém oito artigos, 54 incisos e um parágrafo único, sem anexo ou tabela. Após o recorte, o cotejo com o Markdown revisado teve zero diferenças de tokens. A grafia “panssexuais/polissexuais” permanece conforme a p. 243.

O Anexo LXXII do Decreto nº 10.088/2019 foi identificado como alvo da remissão à Convenção nº 169 da OIT. O link fica pendente no acervo. A norma fixa princípios e deveres próprios dos entes do Sisnama e é diretora. A revisão de tags manteve os termos novos `justica-climatica` e `racismo-ambiental`, conceitos centrais definidos no art. 1º.
