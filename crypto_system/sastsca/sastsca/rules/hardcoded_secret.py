import re
from .base import BaseRule, Finding

class HardcodedSecretRule(BaseRule):
    rule_id = "HARDCODED_SECRET"
    severity = "HIGH"
    message = "Обнаружен захардкоженный секрет (пароль, токен, ключ)"

    def check(self, file_path, lines, code):
        findings = []
        pattern = r"(?i)(password|secret|api_key|token)\s*=\s*['\"].+['\"]"
        for i, line in enumerate(lines):
            if re.search(pattern, line):
                findings.append(Finding(
                    file=file_path, line=i+1, column=1, rule_id=self.rule_id,
                    severity=self.severity, message=self.message, snippet=line.strip()
                ))
        return findings