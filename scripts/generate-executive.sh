#!/bin/bash

set -e

echo "🤖 Generating executive report with AI..."

INPUT_FILE="reports/enriched_findings.json"
SCORE_FILE="reports/risk_score.json"
FILTERED_FILE="reports/filtered_findings.json"
TOP_FILE="reports/top_findings.json"
OUTPUT_FILE="reports/executive_report.md"

# Validaciones

if [ ! -s "$INPUT_FILE" ]; then
echo "❌ Missing enriched findings"
exit 1
fi

if [ ! -s "$SCORE_FILE" ]; then
echo "❌ Missing risk score"
exit 1
fi

echo "🔎 Filtering HIGH/CRITICAL/MEDIUM findings..."

jq '[.[] | select(.severity == "CRITICAL" or .severity == "HIGH" or .severity == "MEDIUM")]' 
"$INPUT_FILE" > "$FILTERED_FILE"

COUNT=$(jq length "$FILTERED_FILE")

if [ "$COUNT" -eq 0 ]; then
echo "⚠️ No relevant findings, using all findings..."
cp "$INPUT_FILE" "$FILTERED_FILE"
fi

echo "📊 Selecting Top 5 findings by weight..."

jq 'sort_by(-.weight) | .[:5]' "$FILTERED_FILE" > "$TOP_FILE"

FINDINGS=$(jq -c '.' "$TOP_FILE")
SCORE=$(jq -c '.' "$SCORE_FILE")

echo "🧠 Building prompt..."

read -r -d '' PROMPT <<EOF
You are a senior Application Security and Risk Advisor.

Analyze the following prioritized security findings and risk score from a software project.

Produce a professional EXECUTIVE REPORT in Markdown.

Include:

1. Overall Security Posture (based on score)
2. Top Business Risks
3. Potential Business Impact
4. Key Recommendations (non-technical)
5. Risk Narrative

Tone:

* Business-oriented
* Concise
* No technical jargon
* Suitable for C-level audience

Risk Score:
$SCORE

Top Findings:
$FINDINGS
EOF

echo "📡 Calling OpenAI API..."

RESPONSE=$(curl https://api.openai.com/v1/responses 
-s 
-H "Authorization: Bearer $OPENAI_API_KEY" 
-H "Content-Type: application/json" 
-d "{
"model": "gpt-5.3",
"input": $(jq -Rs . <<< "$PROMPT")
}")

echo "$RESPONSE" | jq -r '.output[0].content[0].text' > "$OUTPUT_FILE"

echo "✅ Executive report generated: $OUTPUT_FILE"

