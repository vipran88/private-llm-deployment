#!/usr/bin/env bash
set -euo pipefail

API_URL="${API_URL:-http://localhost:8000}"
API_KEY="${API_KEY:-change-me}"

echo "== Health check =="
curl -s "${API_URL}/health" | python3 -m json.tool

echo
echo "== Streaming chat =="
curl -N -s -X POST "${API_URL}/v1/chat" \
  -H "Content-Type: application/json" \
  -H "X-API-Key: ${API_KEY}" \
  -d '{
    "messages": [
      {"role": "user", "content": "In one sentence, what is an LLM?"}
    ],
    "stream": true
  }'
echo
