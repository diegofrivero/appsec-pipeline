import json

def interpret(data):
    summary = data.get("summary", {})
    findings = data.get("top_findings", [])
    score = data.get("quantitative_score", 0)

    has_critical = summary.get("CRITICAL", 0) > 0
    has_high = summary.get("HIGH", 0) > 0

    high_conf_high = any(
        f.get("severity") == "HIGH" and f.get("confidence") == "HIGH"
        for f in findings
    )

    # -----------------------------
    # Reglas de negocio
    # -----------------------------
    if has_critical:
        overall = "CRITICAL"
        message = "Se detectaron vulnerabilidades críticas que requieren remediación inmediata."

    elif high_conf_high:
        overall = "HIGH"
        message = "Se detectaron vulnerabilidades de alto impacto con alta probabilidad de explotación."

    elif has_high:
        overall = "HIGH"
        message = "Existen vulnerabilidades de alto riesgo que deben ser priorizadas."

    elif summary.get("MEDIUM", 0) >= 3:
        overall = "MEDIUM"
        message = "Se identificaron múltiples riesgos moderados que podrían escalar si no se gestionan."

    else:
        overall = "LOW"
        message = "No se identificaron riesgos significativos en este análisis."

    # -----------------------------
    # Ajuste del score
    # -----------------------------
    adjusted_score = score

    if overall == "CRITICAL":
        adjusted_score = min(score, 40)
    elif overall == "HIGH":
        adjusted_score = min(score, 79)

    return {
        "original_score": score,
        "adjusted_score": adjusted_score,
        "overall_risk": overall,
        "executive_summary": message,
        "key_findings": findings[:3]
    }


# -----------------------------
# MAIN
# -----------------------------

INPUT = "reports/risk_score.json"
OUTPUT = "reports/risk_context.json"

with open(INPUT) as f:
    data = json.load(f)

result = interpret(data)

with open(OUTPUT, "w") as f:
    json.dump(result, f, indent=2)

print("🧠 Risk interpretation completed")
