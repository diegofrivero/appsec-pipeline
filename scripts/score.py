import json

# Pesos base por severidad (LOW no se usa)
SEVERITY_WEIGHT = {
    "CRITICAL": 10,
    "HIGH": 7,
    "MEDIUM": 4
}

# Multiplicador por confidence
CONFIDENCE_MULTIPLIER = {
    "HIGH": 1.0,
    "MEDIUM": 0.7,
    "LOW": 0.4
}

def calculate_score(findings):
    total_weight = 0
    counts = {
        "CRITICAL": 0,
        "HIGH": 0,
        "MEDIUM": 0,
        "LOW": 0
    }

    layer_risk = {
        "application": 0,
        "secrets": 0,
        "dependency": 0,
        "infrastructure": 0
    }

    filtered = []

    for f in findings:
        # 1. ignorar falsos positivos
        if f.get("false_positive"):
            continue

        sev = f.get("severity", "LOW")
        conf = f.get("confidence", "MEDIUM")
        layer = f.get("layer", "application")

        counts[sev] = counts.get(sev, 0) + 1

        # 2. ignorar LOW en score
        if sev == "LOW":
            continue

        base = SEVERITY_WEIGHT.get(sev, 0)
        multiplier = CONFIDENCE_MULTIPLIER.get(conf, 0.7)

        weight = base * multiplier
        total_weight += weight

        # acumular por capa
        layer_risk[layer] = layer_risk.get(layer, 0) + weight

        # guardar para top findings
        f["computed_weight"] = weight
        filtered.append(f)

    # -----------------------------
    # Score cuantitativo (0–100)
    # -----------------------------
    # idea: más peso → peor score

    MAX_THEORETICAL = 100  # baseline

    # penalización escalada
    penalty = min(total_weight * 2, 100)

    quantitative_score = max(100 - penalty, 0)

    # -----------------------------
    # Riesgo cualitativo
    # -----------------------------
    if counts["CRITICAL"] > 0:
        qualitative_risk = "CRITICAL"
    elif counts["HIGH"] >= 3:
        qualitative_risk = "HIGH"
    elif counts["HIGH"] >= 1 or counts["MEDIUM"] >= 5:
        qualitative_risk = "MEDIUM"
    else:
        qualitative_risk = "LOW"

    # -----------------------------
    # Top findings (ordenados)
    # -----------------------------
    top_findings = sorted(
        filtered,
        key=lambda x: x.get("computed_weight", 0),
        reverse=True
    )[:5]

    # -----------------------------
    # Normalizar layer risk a 0-100
    # -----------------------------
    max_layer = max(layer_risk.values()) if layer_risk else 1

    for k in layer_risk:
        if max_layer > 0:
            layer_risk[k] = int((layer_risk[k] / max_layer) * 100)

    return {
        "quantitative_score": int(quantitative_score),
        "qualitative_risk": qualitative_risk,
        "summary": {
            **counts,
            "total": sum(counts.values())
        },
        "layer_risk": layer_risk,
        "top_findings": top_findings
    }


# -----------------------------
# MAIN
# -----------------------------

with open("reports/enriched_findings.json") as f:
    findings = json.load(f)

result = calculate_score(findings)

with open("reports/risk_score.json", "w") as f:
    json.dump(result, f, indent=2)

print("📊 Risk Score Summary")
print(json.dumps(result, indent=2))
