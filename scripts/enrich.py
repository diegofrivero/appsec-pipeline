import json
import re

SEVERITY_WEIGHT = {
    "CRITICAL": 10,
    "HIGH": 7,
    "MEDIUM": 4,
    "LOW": 1
}

FALSE_POSITIVE_KEYWORDS = [
    "keycloak",
    "example",
    "sample",
    "test",
    "dummy",
    "placeholder",
    "username",
    "model",
    "schema"
]

REAL_KEY_PATTERNS = [
    r"AKIA[0-9A-Z]{16}",         # AWS
    r"sk_live_[0-9a-zA-Z]{24}",  # Stripe
    r"ghp_[0-9a-zA-Z]{36}",      # GitHub
]

def classify(category):
    if not category:
        return "General Risk"

    c = category.lower()

    if "secret" in c or "key" in c:
        return "Secrets Exposure"
    if "sql" in c or "injection" in c:
        return "Injection"
    if "auth" in c:
        return "Authentication"
    if "crypto" in c:
        return "Cryptography"
    if "cve" in c or "vuln" in c:
        return "Vulnerable Dependency"

    return "General Risk"


# -----------------------------
# Gitleaks helpers
# -----------------------------

def contains_false_keywords(f):
    text = (f.get("message", "") + str(f.get("file", ""))).lower()
    return any(k in text for k in FALSE_POSITIVE_KEYWORDS)

def matches_known_pattern(f):
    text = f.get("message", "")
    return any(re.search(p, text) for p in REAL_KEY_PATTERNS)

def is_false_positive_gitleaks(f):
    if f["tool"] != "gitleaks":
        return False

    # Si claramente es contexto técnico o doc → FP
    if contains_false_keywords(f) and not matches_known_pattern(f):
        return True

    return False


def confidence_gitleaks(f):
    score = 0

    # 1. patrón real fuerte
    if matches_known_pattern(f):
        score += 2

    # 2. longitud (proxy simple de entropía)
    if len(f.get("message", "")) > 20:
        score += 1

    # 3. no contiene keywords sospechosas
    if not contains_false_keywords(f):
        score += 1

    # 4. contexto archivo (.md penaliza pero no elimina)
    if f.get("file", "").endswith(".md"):
        score -= 1
    else:
        score += 1

    # Normalización
    if score >= 4:
        return "HIGH"
    elif score >= 2:
        return "MEDIUM"
    else:
        return "LOW"


def confidence_default(f):
    if f["severity"] in ["CRITICAL", "HIGH"]:
        return "HIGH"
    return "MEDIUM"


# -----------------------------
# MAIN
# -----------------------------

with open("reports/unified_findings.json") as f:
    data = json.load(f)

enriched = []

for f in data:
    sev = (f.get("severity") or "LOW").upper()
    weight = SEVERITY_WEIGHT.get(sev, 1)

    confidence = confidence_default(f)
    false_positive = False

    if f["tool"] == "gitleaks":
        false_positive = is_false_positive_gitleaks(f)
        confidence = confidence_gitleaks(f)

    enriched.append({
        **f,
        "severity": sev,
        "weight": weight,
        "risk_type": classify(f.get("category")),
        "confidence": confidence,
        "false_positive": false_positive
    })

with open("reports/enriched_findings.json", "w") as f:
    json.dump(enriched, f, indent=2)

print("✅ Enrichment completed (refined Gitleaks logic + confidence scoring)")
