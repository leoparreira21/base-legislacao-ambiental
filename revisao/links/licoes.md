# Lições — conferência dos links

## Piloto de 29/12/2026
- A identidade do ato prevalece sobre um número isolado: o Decreto-Lei federal 147/1967 não é lei ordinária; o Decreto 6.660/2008 regulamenta a Mata Atlântica e é federal; o Decreto 5.051/2004 promulgou a Convenção OIT 169. Não trocar as citações históricas por atos posteriores.
- Nas novas redações da Lei 12.693/2012, o contexto passa para a lei alterada mesmo com aspas em vez de blocos de citação. Quando ela não está na base, linkar a norma, e não um ID presumido.
- Na IN IAT 37/2025, distinguir art. 29 § 3º da Lei 12.651 (CAR) do rótulo espúrio gerado no art. 31. Não corrigir estrutura nesta tarefa. Os links para a Resolução SEMA 21/2009 e outras normas ausentes ficam pendentes.
- O art. 10 da Convenção da Diversidade Biológica no Decreto 2.519/1998 não tem ID; apontar ao anexo existente. A referência ao Capítulo XIII da Lei 12.651 não tem ID; não criar ID nesta tarefa.
- A ficha de aplicabilidade da Lei 12.651 guarda SHA-256 de todos os bytes do Markdown. Após comprovar identidade do texto e IDs, atualizou-se exclusivamente o hash de origem, sem alterar aplicações; validar_aplicabilidade.py valida as 5 fichas.
- Verificadas as URLs existentes em notas da Portaria IAP 34 e Lei 12.693: SIA, DIOE, normas.leg.br e GitHub retornaram HTTP 200. A validade do destino não prova a vigência da norma. Para a divergência no Decreto 6.514/2008, o Planalto confirma 22/07/2008, sem modificar a grafia na norma citante.
- Na próxima execução iniciar pelo controle; manter pendentes normas em outros PRs. Não reabrir o piloto integrado sem pedido.

## Lote de 30/12/2026
- A IN IAT 13/2025, art. 6º, cita IAP 65 de 23/02/2021: o DIOE [p. 65](https://www.dioe.pr.gov.br/portal/edicoes/download/11523/65) identifica o ato IAT 65 de 22/02, publicado em 23/02, sobre EIA/RIMA de plantios exóticos. A IN IAT 27/2025, art. 7º, menciona IAP 699/2024: DIOE [pp. 45–46](https://www.dioe.pr.gov.br/portal/edicoes/download/15470/45) confirma IAT 699 de 18/12/2024 sobre serraria móvel. Conservar o texto e ligar aos destinos identificados, com nota; não alterar relações tipadas nesta tarefa.
- IN IAT 29/2025, art. 14: o [PDF oficial, p. 7](https://www.iat.pr.gov.br/sites/agua-terra/files/documento/2025-06/instrucao_normativa_29-2025-af_para_supressao_de_floresta_plantada-23754709-8-republicado.pdf#page=7) confirma revogação expressa das Portarias IAP 63/2006 e 256/2011; ambas ainda constam vigentes. Registre em observação e encaminhe à revisão de vigência, sem modificar os atos nesta tarefa.
- Não linkar uma remissão interna materialmente incompatível sem esclarecer: IN 14/2025 art. 6º § 2º cita o inciso VI (CAR), mas o projeto está no VII. Anexos citados sem IDs não recebem âncoras inventadas. Anotar também anos convertidos em itens (IN 19/2025 art. 9º § 6º e IN 29/2025 art. 3º III).
- Após prova de igualdade do texto e dos IDs, atualizar apenas o SHA-256 nas fichas de aplicabilidade das quatro IN que possuem ficha, sem reescrever aplicações.
- A geração integral também limpou uma duplicação preexistente do índice HTML (duas listas de 1.587 entradas idênticas); como não decorre da revisão de links, preservei o índice da main e incluí apenas as sete páginas afetadas. Corrigir o índice separadamente.
