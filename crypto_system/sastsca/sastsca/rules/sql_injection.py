import re
from .base import BaseRule, Finding

class SqlInjectionRule(BaseRule):
    rule_id = "SQL_INJECTION"
    severity = "HIGH"
    message = "Возможная SQL-инъекция через конкатенацию строк"

    def check(self, file_path, lines, code):
        findings = []
        pattern = r"(?i)(execute|query)\s*\(\s*[\"'].*?[\"']\s*\+"
        for i, line in enumerate(lines):
            if re.search(pattern, line):
                findings.append(Finding(
                    file=file_path, line=i+1, column=1, rule_id=self.rule_id,
                    severity=self.severity, message=self.message, snippet=line.strip()
                ))
        return findings