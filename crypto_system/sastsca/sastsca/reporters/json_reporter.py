import json
from datetime import datetime

def generate(findings, vulns, output_path):
    data = {
        "timestamp": datetime.now().isoformat(),
        "sast_findings": [f.to_dict() for f in findings],
        "sca_vulnerabilities": [v.to_dict() for v in vulns]
    }
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)