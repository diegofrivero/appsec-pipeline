import json

def load(path):
    with open(path) as f:
        return json.load(f)

# -----------------------------
# Helpers
# -----------------------------

def map_semgrep_severity(sev):
    if not sev:
        return "LOW"

    sev = sev.upper()

    if sev == "ERROR":
        return "HIGH"
    elif sev == "WARNING":
        return "MEDIUM"
    elif sev == "INFO":
        return "LOW"

    return "LOW"


def normalize_severity(sev):
    if not sev:
        return "LOW"

    sev = sev.upper()

    if sev in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]:
        return sev

    return "LOW"


# -----------------------------
# MAIN
# -----------------------------

findings = []

# -----------------------------
# Semgrep
# -----------------------------
for r in load("results/semgrep.json").get("results", []):
    raw_sev = r.get("extra", {}).get("severity")

    findings.append({
        "tool": "semgrep",
        "severity": map_semgrep_severity(raw_sev),
        "file": r.get("path"),
        "message": r.get("extra", {}).get("message"),
        "category": r.get("check_id")
    })

# -----------------------------
# Bandit
# -----------------------------
for r in load("results/bandit.json").get("results", []):
    findings.append({
        "tool": "bandit",
        "severity": normalize_severity(r.get("issue_severity")),
        "file": r.get("filename"),
        "message": r.get("issue_text"),
        "category": r.get("test_id")
    })

# -----------------------------
# Gitleaks
# -----------------------------
for r in load("results/gitleaks.json"):
    findings.append({
        "tool": "gitleaks",
        "severity": "HIGH",  # secrets siempre alto impacto
        "file": r.get("File"),
        "message": r.get("Description"),
        "category": r.get("RuleID")
    })

# -----------------------------
# Trivy (FS + deps)
# -----------------------------
for r in load("results/trivy.json").get("Results", []):
    for v in r.get("Vulnerabilities", []) or []:
        findings.append({
            "tool": "trivy",
            "severity": normalize_severity(v.get("Severity")),
            "file": r.get("Target"),
            "message": v.get("Title"),
            "category": v.get("VulnerabilityID"),
            "package": v.get("PkgName")
        })

# -----------------------------
# Trivy IaC
# -----------------------------
try:
    trivy_iac = load("results/trivy-iac.json")
    for r in trivy_iac.get("Results", []):
        for m in r.get("Misconfigurations", []) or []:
            findings.append({
                "tool": "trivy-iac",
                "severity": normalize_severity(m.get("Severity")),
                "file": r.get("Target"),
                "message": m.get("Title"),
                "category": m.get("ID")
            })
except Exception:
    pass  # opcional, no rompe si no existe

# -----------------------------
# OUTPUT
# -----------------------------

with open("reports/unified_findings.json", "w") as f:
    json.dump(findings, f, indent=2)

print("✅ Normalization completed (Semgrep mapped to standard severity model)")
