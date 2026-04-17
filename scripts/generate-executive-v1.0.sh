#!/bin/bash

set -e

echo "🤖 Generating executive report with AI..."

INPUT_FILE="reports/enriched_findings.json"
SCORE_FILE="reports/risk_score.json"
OUTPUT_FILE="reports/executive_report.md"

if [ ! -s "$INPUT_FILE" ]; then
  echo "❌ Missing enriched findings"
  exit 1
fi

if [ ! -s "$SCORE_FILE" ]; then
  echo "❌ Missing risk score"
  exit 1
fi

FINDINGS=$(cat $INPUT_FILE | jq -c '.')
SCORE=$(cat $SCORE_FILE | jq -c '.')

PROMPT=$(cat <<EOF
You are a senior Application Security and Risk Advisor.

Analyze the following security findings and risk score from a software project.

Produce a professional EXECUTIVE REPORT in Markdown.

Include:

1. Overall Security Posture (based on score)
2. Top 3 Business Risks
3. Potential Business Impact
4. Key Recommendations (non-technical)
5. Risk Narrative (realistic attack scenarios)

Tone:
- Business-oriented
- Concise
- No technical jargon
- Suitable for C-level audience

Risk Score:
$SCORE

Findings:
$FINDINGS
EOF
)

RESPONSE=$(curl https://api.openai.com/v1/responses \
  -s \
  -H "Authorization: Bearer $OPENAI_API_KEY" \
  -H "Content-Type: application/json" \
  -d "{
    \"model\": \"gpt-5.3\",
    \"input\": \"$PROMPT\"
  }")

echo "$RESPONSE" | jq -r '.output[0].content[0].text' > $OUTPUT_FILE

echo "✅ Executive report generated: $OUTPUT_FILE"
