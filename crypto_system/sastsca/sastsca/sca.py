import requests
from dataclasses import dataclass, asdict
from sastsca.parsers.requirements import parse_requirements

@dataclass
class Vulnerability:
    package: str
    version: str
    osv_id: str
    severity: str
    summary: str
    fixed_version: str

    def to_dict(self):
        return asdict(self)

def scan_dependencies(path, config):
    deps = parse_requirements(path)
    vulns = []
    osv_url = "https://api.osv.dev/v1/query"

    for dep in deps:
        payload = {"package": {"name": dep["name"], "ecosystem": "PyPI"}, "version": dep["version"]}
        try:
            response = requests.post(osv_url, json=payload, timeout=5)
            if response.status_code == 200:
                data = response.json()
                for v in data.get("vulns", []):
                    # Извлекаем безопасную версию
                    fixed_ver = "Unknown"
                    for affected in v.get("affected", []):
                        for range in affected.get("ranges", []):
                            for event in range.get("events", []):
                                if "fixed" in event:
                                    fixed_ver = event["fixed"]
                                    break
                                    
                    severity = "UNKNOWN"
                    # Умный парсинг критичности
                    severity = "UNKNOWN"
                    # 1. Смотрим в массив severity (там бывает CVSS)
                    for sev in v.get("severity", []):
                        score = str(sev.get("score", "")).upper()
                        if "CRITICAL" in score: severity = "CRITICAL"
                        elif "HIGH" in score: severity = "HIGH"
                        elif "MEDIUM" in score: severity = "MEDIUM"
                        elif "LOW" in score: severity = "LOW"
                    
                    # 2. Если OSV не дал оценку, смотрим в database_specific
                    if severity == "UNKNOWN":
                        db_specific = v.get("database_specific", {})
                        if "severity" in db_specific:
                            severity = db_specific["severity"].upper()
                            # Приводим MODERATE к MEDIUM
                            if severity == "MODERATE":
                                severity = "MEDIUM"
                        else:
                            # Если совсем нет данных, ставим HIGH для уязвимостей, у которых есть фикс
                            severity = "HIGH" if fixed_ver != "Unknown" else "MEDIUM"

                    vulns.append(Vulnerability(
                        package=dep["name"], version=dep["version"],
                        osv_id=v.get("id"), severity=severity,
                        summary=v.get("summary", "No summary"), fixed_version=fixed_ver
                    ))
        except requests.RequestException:
            pass # Игнорируем ошибки сети в рамках учебного проекта
            
    return vulns