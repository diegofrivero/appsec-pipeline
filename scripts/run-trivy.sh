#!/bin/sh

SBOM_PATH="/results/sbom.json"
OUTPUT="/results/trivy-sbom.json"

echo "[INFO] Waiting for SBOM..."

# ⏳ Espera activa (máx 60s)
for i in $(seq 1 30); do
  if [ -f "$SBOM_PATH" ]; then
    echo "[INFO] SBOM found"
    break
  fi
  echo "[INFO] Waiting... ($i)"
  sleep 2
done

# ❌ Si no aparece
if [ ! -f "$SBOM_PATH" ]; then
  echo "[ERROR] SBOM not found after timeout"
  exit 1
fi

# 🔁 Retry loop
MAX_RETRIES=3
COUNT=1

while [ $COUNT -le $MAX_RETRIES ]; do
  echo "[INFO] Running Trivy (attempt $COUNT)..."

  trivy sbom "$SBOM_PATH" --format json -o "$OUTPUT"
  
  if [ $? -eq 0 ]; then
    echo "[INFO] Trivy scan completed successfully"
    exit 0
  fi

  echo "[WARN] Trivy failed, retrying..."
  COUNT=$((COUNT+1))
  sleep 3
done

echo "[ERROR] Trivy failed after $MAX_RETRIES attempts"
exit 1
