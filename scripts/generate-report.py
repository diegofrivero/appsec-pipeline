import json
from collections import Counter

with open("reports/unified_findings.json") as f:
    data = json.load(f)

severity_count = Counter([f["severity"] for f in data])

report = f"""
# Security Scan Report

## Summary
- Total findings: {len(data)}
- Critical/High: {severity_count.get('HIGH', 0)}
- Medium: {severity_count.get('MEDIUM', 0)}
- Low: {severity_count.get('LOW', 0)}

## Top Risk Categories
"""

categories = Counter([f["category"] for f in data]).most_common(10)

for cat, count in categories:
    report += f"- {cat}: {count}\n"

with open("reports/technical_report.md", "w") as f:
    f.write(report)
