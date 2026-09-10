#!/usr/bin/env bash
# Restore AI chat + scan advice on the GCP VM (Ollama + app services).
set -euo pipefail

echo "=== 1) Start Ollama ==="
sudo systemctl enable ollama 2>/dev/null || true
sudo systemctl start ollama 2>/dev/null || true
sleep 2

if ! curl -sf http://127.0.0.1:11434/api/tags >/dev/null; then
  echo "ERROR: Ollama is not responding on 127.0.0.1:11434"
  echo "Try: sudo systemctl status ollama"
  exit 1
fi
echo "OK: Ollama is running locally"

echo "=== 2) Ensure ~/.env uses local AI ==="
ENV_FILE="$HOME/.env"
if [[ -f "$ENV_FILE" ]]; then
  grep -q '^OLLAMA_BASE_URL=' "$ENV_FILE" && sed -i 's|^OLLAMA_BASE_URL=.*|OLLAMA_BASE_URL=http://127.0.0.1:11434|' "$ENV_FILE" || echo 'OLLAMA_BASE_URL=http://127.0.0.1:11434' >> "$ENV_FILE"
  grep -q '^OLLAMA_API_KEY=' "$ENV_FILE" && sed -i 's|^OLLAMA_API_KEY=.*|OLLAMA_API_KEY=|' "$ENV_FILE" || echo 'OLLAMA_API_KEY=' >> "$ENV_FILE"
else
  echo "OLLAMA_BASE_URL=http://127.0.0.1:11434" > "$ENV_FILE"
  echo "OLLAMA_API_KEY=" >> "$ENV_FILE"
fi
echo "OK: .env points to local Ollama"

echo "=== 3) Restart web + mobile API ==="
sudo systemctl restart maize-web 2>/dev/null || true
sudo systemctl restart maize-api 2>/dev/null || true
sleep 3

echo "=== 4) Health checks ==="
curl -sf http://127.0.0.1:7860 >/dev/null && echo "OK: Gradio web (7860)" || echo "WARN: Gradio not on 7860"
curl -sf http://127.0.0.1:8000/health >/dev/null && echo "OK: FastAPI (8000)" || echo "WARN: FastAPI not on 8000"
curl -sf http://127.0.0.1:8000/health/ai | head -c 300 || true
echo ""
echo "Done. Test chat at https://mahindiapp.duckdns.org"
