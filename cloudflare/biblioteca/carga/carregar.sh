#!/usr/bin/env bash
# Passo "Carregar no D1" do implantar-biblioteca.yml: instala o cheerio e roda a carga.
# Precisa de CF_API_TOKEN (D1 Editar) e CF_ACCOUNT_ID; o id do banco vem do wrangler.jsonc
# e o commit de comparação da primeira carga, do evento do push.
set -euo pipefail
pasta="$(cd "$(dirname "$0")" && pwd)"
npm ci --prefix "$pasta" --no-audit --no-fund
node "$pasta/carregar-d1.mjs" "$@"
