# API da busca por sentido (v1)

Contrato estável da busca por sentido para aplicativos externos, a começar pelo **IAT Report**.
O motor é o mesmo do modo "Por sentido" da biblioteca (`buscarPorSentido` em
`cloudflare/biblioteca/worker.mjs`; regras no README, "Consulta no texto", e em
`consultas/regras-busca.md`). A v1 só muda a forma da resposta: campos com nomes fixos, links
absolutos, erros com código e o critério de corte declarado em cada resposta.

Especificação: `cloudflare/biblioteca/openapi.json` (OpenAPI 3.1), servida em
`GET /api/v1/openapi.json`. A rota antiga (`/api/buscar?modo=sentido`) continua a servir o site.

## História da API

Feita antes da especificação, no método das aulas de design de API (história → especificação →
lint → protótipo).

1. **Quem**: o aplicativo IAT Report, ao redigir uma informação técnica sobre um empreendimento
   ou uma atividade.
2. **Precisa de quê**: descrever a atividade em linguagem natural ("licenciamento de extração de
   areia em leito de rio") e receber as normas que tratam do assunto, mesmo sem as mesmas palavras.
3. **Para quê**: fundamentar o texto com a norma e o dispositivo certos, com link que abre o
   dispositivo na biblioteca.
4. **Entrada**: a pergunta (até 4.000 caracteres) e, se quiser, os filtros da biblioteca (tipo de
   norma, esfera, ano, tipo de dispositivo, revogadas).
5. **Saída e limites**: lista de normas em ordem, com os dispositivos de cada uma, e os
   dispositivos de normas gerais; cada item com a nota de semelhança e a URL. São **sugestões**:
   a lista vazia é resposta válida (nada passou da nota mínima, que nunca é afrouxada) e nenhuma
   sugestão é parecer jurídico nem atesta vigência.

## Decisões de design

| Decisão | Escolha | Motivo |
|---|---|---|
| Rota | `GET` e `POST /api/v1/sentido` | GET para perguntas curtas e testes no navegador; POST para descrições longas de empreendimento, que não cabem bem na URL. Mesmo contrato. |
| Versão | `/v1` no caminho e `versao` na resposta | Mudança incompatível vira `/v2`; a v1 continua. Campos novos podem entrar na v1 (o cliente deve ignorar campos que não conhece). |
| Acesso | Aberta, sem chave | Igual às outras rotas de consulta (decisão de Leo, 08/12/2026). |
| CORS | `Access-Control-Allow-Origin: *` | O IAT Report pode chamar do navegador. |
| Links | URL absoluta (`url`) | O aplicativo não está na origem da biblioteca; o link relativo do site (`norma.html#art4`) não serviria. |
| Erros | `{ "erro": { "codigo", "mensagem" } }` | Código fixo para o programa decidir; mensagem em português para mostrar ao usuário. |
| Lacunas | Busca vazia entra nas lacunas; `registrar_lacuna=false` desliga | Pergunta real sem resposta é lacuna da base; testes do aplicativo não devem poluir a lista. |
| Cache | `no-store` | A base e os vetores mudam a cada deploy e a cada rodada do cron. |

## Exemplo

```
GET /api/v1/sentido?q=extração%20de%20areia%20em%20rio&esfera=estadual
```

```json
{
  "versao": "1",
  "consulta": { "q": "extração de areia em rio", "filtros": { "tipo_norma": [], "esfera": ["estadual"], "ano": [], "tipo_dispositivo": null, "ocultar_revogados": true } },
  "criterios": { "modelo": "@cf/baai/bge-m3", "nota_minima_dispositivo": 0.65, "nota_minima_norma": 0.65 },
  "total": 1,
  "normas": [{
    "slug": "in-iat-...", "nome": "...", "ementa": "...", "tipo_norma": "...", "esfera": "estadual", "ano": 2025,
    "situacao": "vigente", "nota": 0.71, "uso": "norma", "ambito_citado": ["extração de areia"],
    "via_termo_geral": false, "por_palavra": null, "url": "https://…/in-iat-....html",
    "total_dispositivos": 1,
    "dispositivos": [{ "id": "art4_cpt_inc7", "rotulo": "Art. 4º, caput, inciso VII", "tipo": "inciso", "texto": "...", "estrutura": "...", "revogado": false, "nota": 0.68, "url": "https://…/in-iat-....html#art4_cpt_inc7", "norma": { "slug": "in-iat-...", "nome": "..." } }]
  }],
  "dispositivos_gerais": [],
  "sugestoes_pesquisa": ["mineração"],
  "aviso": "Sugestões por semelhança de sentido. Não substituem a leitura da norma nem confirmam vigência."
}
```
