# 🔐 Code Security Analysis Pipeline

Pipeline local para análisis estático de código (SAST + SCA + Secrets) con generación de reportes técnicos y ejecutivos.

---

## 🎯 Objetivo

Este proyecto permite analizar un repositorio de código de forma **rápida, privada y automatizada**, generando:

* 📊 Inventario de dependencias (SBOM)
* 🛡️ Vulnerabilidades en código y librerías
* 🔑 Exposición de secretos
* 📈 Score de riesgo
* 📄 Reporte técnico
* 🤖 Input listo para generar reporte ejecutivo con IA

---

## 🧱 Arquitectura

```text
repo → scanners → normalize → enrich → score → report
```

### 🔍 Scanners utilizados

* **Semgrep** → análisis estático (SAST)
* **Bandit** → seguridad en Python
* **Gitleaks** → detección de secretos
* **Trivy** → vulnerabilidades en dependencias
* **Syft** → generación de SBOM

---

## 📁 Estructura del proyecto

```bash
code-review/
├── repo/                # Código a analizar
├── results/             # Outputs crudos de herramientas
├── reports/             # Resultados procesados
├── scripts/
│   ├── normalize.py
│   ├── enrich.py
│   ├── score.py
│   └── generate-report.py
├── docker-compose.yml
└── scan.sh
```

---

## ⚙️ Requisitos

* Docker + Docker Compose
* Python 3
* jq (para procesamiento JSON)

Instalar `jq` (Mac):

```bash
brew install jq
```

---

## 🚀 Uso

### 1. Clonar repositorio a analizar

Copiar el código dentro de:

```bash
repo/
```

---

### 2. Ejecutar pipeline

```bash
chmod +x scan.sh
./scan.sh
```

---

### 3. Resultados

#### 📂 `/results/` (raw data)

* `semgrep.json`
* `bandit.json`
* `gitleaks.json`
* `trivy.json`
* `sbom.json`

---

#### 📂 `/reports/` (procesado)

* `unified_findings.json`
* `enriched_findings.json`
* `risk_score.json`
* `technical_report.md`

---

## 📊 Modelo de riesgo

El pipeline combina:

### 🔢 Risk Score (0–100)

Basado en severidad agregada de findings.

---

### ⚠️ Risk Level (dominante)

Reglas:

* **CRITICAL** → si existe al menos una vulnerabilidad crítica
* **HIGH** → múltiples vulnerabilidades altas
* **MEDIUM / LOW** → según score

👉 Importante:

> El nivel de riesgo tiene prioridad sobre el score numérico.

---

## 🧠 Enriquecimiento

Cada finding se clasifica automáticamente en:

* Secrets Exposure
* Injection
* Authentication
* Cryptography
* Vulnerable Dependencies
* General Risk

---

## 🤖 Generación de reporte ejecutivo (manual con IA)

El pipeline genera:

```bash
reports/enriched_findings.json
reports/risk_score.json
```

👉 Usar estos archivos como input en un chatbot con el siguiente prompt:

---

### 📄 Prompt sugerido

```
You are a senior Application Security and Risk Advisor.
Analyze the following security findings from a codebase.
Your task is to produce TWO outputs:
---
1) EXECUTIVE REPORT (for non-technical stakeholders)
Include:
- Overall security posture (based on risk score)
- Top 3 business risks
- Potential business impact (data breach, service disruption, compliance)
- Clear recommendations (non-technical)
Tone:
- Concise
- Business-oriented
- No technical jargon
---
2) TECHNICAL REPORT
Include:
- Top vulnerabilities by severity
- Affected areas (code, dependencies, secrets)
- Root cause patterns
- Prioritized remediation plan
---
3) RISK NARRATIVE
Explain:
- What could realistically happen if these issues are exploited
- Likelihood vs impact
- Attack scenarios
---
Risk Interpretation Rules:

- The presence of ANY CRITICAL vulnerability MUST be treated as CRITICAL RISK, regardless of the numeric score.
- Multiple HIGH vulnerabilities SHOULD be treated as HIGH RISK.
- A score above 70 does NOT imply low risk if critical or high vulnerabilities are present.
- Prioritize severity over aggregate score when forming conclusions.

Output Format:

- Generate the report in a clean iand professional PDF file.
- Use a professional dark theme (dark background, light text).
- Ensure readability and proper spacing.
- Use sections with clear headings and accessible via clicks.
- Avoid excessive styling; keep it executive-friendly.
---

```

---

## 🔐 Privacidad

* Todo el análisis se ejecuta localmente
* No se envía código a servicios externos
* Solo se comparte información si se usa IA manualmente

---

## ⚠️ Limitaciones

* Falsos positivos posibles (especialmente en SAST)
* Score simplificado (no reemplaza auditoría formal)
* No incluye análisis dinámico (DAST)

---

## 🚀 Mejoras futuras

* Dashboard de resultados
* Integración CI/CD
* Export a PDF
* Trending de vulnerabilidades
* Afinar scoring (CVSS-based)

---

## 🏁 Conclusión

Este pipeline permite:

✔️ Evaluar seguridad de código rápidamente
✔️ Obtener visibilidad real de riesgos
✔️ Traducir findings técnicos a impacto de negocio

---

**Uso recomendado:** auditorías internas, revisiones de seguridad, due diligence técnico.

