# 🔐 Code Security Analysis Pipeline

Pipeline local para análisis de seguridad de código (SAST + SCA + Secrets) con scoring de riesgo **determinístico** y generación de reportes asistidos por IA.

---

## 🎯 Objetivo

Analizar un repositorio de código de forma **rápida, privada y automatizada**, generando:

- 📊 Inventario de dependencias (SBOM)
- 🛡️ Vulnerabilidades en código y librerías
- 🔑 Exposición de secretos
- 📈 Score de riesgo cuantitativo (0–100)
- ⚠️ Clasificación cualitativa de riesgo
- 📄 Reporte técnico estructurado
- 🤖 Input optimizado para generación de reportes ejecutivos con IA

---

## 🧱 Arquitectura

```text
repo → scanners → normalize → enrich → score → interpret → report
```

## 🔍 Scanners utilizados

- **Semgrep** → análisis estático (SAST)
- **Bandit** → seguridad en Python
- **Gitleaks** → detección de secretos
- **Trivy** → vulnerabilidades en dependencias
- **Syft** → generación de SBOM

---

## 📁 Estructura del proyecto

```bash
code-review/
├── repo/ # Código a analizar
├── results/ # Outputs crudos de herramientas
├── reports/ # Resultados procesados
├── scripts/
│ ├── normalize.py
│ ├── enrich.py
│ ├── score.py
│ ├── interpret_risk.py
│ └── generate-report.py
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

Clonar ele repo a analizar (git clone), o copiar el código dentro de:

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

## 📂 Outputs

### `/results/` (raw)

- semgrep.json
- bandit.json
- gitleaks.json
- trivy.json
- sbom.json

---

### `/reports/` (procesado)

- unified_findings.json
- enriched_findings.json
- risk_score.json
- risk_context.json
- technical_report.md

---

# 📊 Modelo de Riesgo

El sistema utiliza un modelo híbrido compuesto por:


## 1. 🔢 Score Cuantitativo (0–100)

Representa el nivel de **exposición acumulada**.

### Principios

- Parte de **100 (seguro)**
- Se descuentan puntos según findings relevantes
- Se ignoran:
  - LOW
  - false_positive = true
  - confidence = LOW

---

### Fórmula
```bash
score = 100 - normalized_risk
```
Donde:
```bash
computed_weight = weight * confidence_factor
```

### Principio clave

> La severidad domina sobre el score numérico.

---

## 3. 🧠 Interpretación de Riesgo (`risk_context.json`)

Capa final orientada a negocio.

Ejemplo:

```json
{
  "original_score": 74,
  "adjusted_score": 74,
  "overall_risk": "HIGH",
  "executive_summary": "...",
  "key_findings": [...]
}
```

## ⚙️ Función
* **Ajusta el score** a contexto real.
* **Prioriza** hallazgos relevantes.
* **Genera narrativa base** para IA.

---

## 🧠 Enriquecimiento de Hallazgos
Cada hallazgo (*finding*) incluye los siguientes metadatos:

* `severity`
* `weight`
* `confidence`
* `false_positive`
* `computed_weight`
* `risk_type`
* `layer`

### Clasificación por Tipo de Riesgo (`risk_type`)
- Secrets Exposure
- Injection
- Authentication
- Cryptography
- Vulnerable Dependency
- General Risk

### Clasificación por Capa (`layer`)
- **application**
- **dependency**
- **secrets**
- **infrastructure**

---

## 🔐 Manejo de Falsos Positivos
*Actualmente aplicado principalmente a Gitleaks mediante heurísticas simples.*

Se consideran potenciales falsos positivos si el archivo es `.md`, `.txt`, o `.example` (contenido documentado, no ejecutable).

> **Ejemplo:** Un archivo `README.md` con una API key documentada se marca como posible falso positivo.

### Política de Filtrado
1.  Si `false_positive = true` → **Se ignora en scoring.**
2.  Si `confidence = LOW` → **Se ignora en scoring.**
3.  **Resto:** Requiere validación manual.

---

## 🎯 Uso de Confidence
* **Gitleaks:** Se calcula automáticamente.
* **Otras herramientas:**
    * Se asigna por defecto (`MEDIUM`).
    * Debe validarse manualmente.

---

## 🤖 Uso con IA
### Archivos Generados
* `reports/enriched_findings.json`
* `reports/risk_score.json`
* `reports/risk_context.json` (**Fuente de verdad**)

### Reglas para la IA
* **NO** recalcular riesgo.
* **NO** modificar severidades.
* **NO** contradecir: `overall_risk` o `adjusted_score`.
* **Ignorar:** Hallazgos con severidad `LOW`, `false_positive = true` o `confidence = LOW`.

---

## 🎨 Visualización del Score
El score se representa como un tacómetro basado en los siguientes rangos:

| Rango | Color | Interpretación |
| :--- | :--- | :--- |
| 0–30 | 🔴 Rojo | Riesgo alto |
| 30–60 | 🟠 Naranja | Riesgo elevado |
| 60–80 | 🟡 Amarillo | Riesgo moderado |
| 80–100 | 🟢 Verde | Riesgo bajo |

---

## 🔐 Principios del Sistema
* ✅ **Determinístico**
* ✅ **Auditable**
* ✅ **Reproducible**
* ✅ **Sin dependencia de IA para decisiones** (IA solo para explicación y comunicación).

---

## ⚠️ Limitaciones
* Falsos positivos posibles en SAST.
* *Confidence* parcial en ciertas herramientas.
* No incluye DAST.
* No reemplaza la auditoría manual.

---

## 🏁 Conclusión
Este pipeline permite:
1.  Evaluar la seguridad del código de forma consistente.
2.  Reducir el ruido (*false positives*).
3.  Priorizar riesgos reales.
4.  Traducir *findings* técnicos a impacto de negocio.

---

## 📌 Uso Recomendado
* Auditorías internas.
* Due diligence técnico.
* Revisiones de seguridad en Pull Requests (PRs).