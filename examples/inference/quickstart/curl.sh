#!/usr/bin/env bash
set -euo pipefail

: "${MOSS_PROJECT_ID:?Set MOSS_PROJECT_ID}"
: "${MOSS_PROJECT_KEY:?Set MOSS_PROJECT_KEY}"

curl --fail-with-body -sS https://inference.moss.dev/v1/responses \
  -H "Authorization: Bearer $MOSS_PROJECT_ID:$MOSS_PROJECT_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "moss/fastlane-1",
    "instructions": "You are the support agent for Acme.",
    "input": "Write a one-sentence greeting for a customer."
  }'
echo
