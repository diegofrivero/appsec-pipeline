#!/bin/bash

set -e

echo "🚀 Starting Security Pipeline..."

# 1. limpiar

echo "🧹 Cleaning..."
rm -rf results/* reports/*
mkdir -p results reports

# 2. ejecutar scans

echo "🔍 Running scanners..."
docker compose down -v
docker compose up --build

# 3. validar outputs

echo "✅ Validating outputs..."

FILES=(
"semgrep.json"
"bandit.json"
"gitleaks.json"
"trivy.json"
"trivy-iac.json"
"sbom.json"
)

for f in "${FILES[@]}"; do
if [ ! -s "results/$f" ]; then
echo "❌ Missing or empty: $f"
exit 1
fi
done

echo "✅ All scan outputs OK"

# 4. normalizar

echo "🧠 Normalizing..."
python3 scripts/normalize.py

# 5. enriquecer

echo "🔎 Enriching findings..."
python3 scripts/enrich.py

# 6. scoring

echo "📊 Calculating risk score..."
python3 scripts/score.py

# 7. interpretación de riesgo (NUEVO)
echo "🧠 Interpreting risk..."
sh scripts/interpret_risk.sh

# 8. reporte técnico base

echo "📄 Generating report..."
python3 scripts/generate-report.py

echo ""
echo "🎉 Pipeline completed!"
echo ""
echo "📊 Risk score:"
cat reports/risk_score.json
echo ""
echo "📁 Reports available in /reports"

