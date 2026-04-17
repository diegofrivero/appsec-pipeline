#!/bin/sh

set -e

echo "🧠 Interpreting risk..."

# Detectar entorno
if [ -d "/reports" ]; then
  BASE_PATH="/reports"
else
  BASE_PATH="./reports"
fi

INPUT="$BASE_PATH/risk_score.json"
OUTPUT="$BASE_PATH/risk_context.json"

# Validación de input
if [ ! -s "$INPUT" ]; then
  echo "❌ Missing or empty risk_score.json"
  exit 1
fi

# Ejecutar interpretación
python3 scripts/interpret_risk.py

# Validar output
if [ ! -s "$OUTPUT" ]; then
  echo "❌ Failed to generate risk_context.json"
  exit 1
fi

echo "✅ Risk interpretation completed"
echo ""
echo "📄 Risk context:"
cat "$OUTPUT"
