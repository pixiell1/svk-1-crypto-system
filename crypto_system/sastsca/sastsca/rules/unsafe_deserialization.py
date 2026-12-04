import re
from .base import BaseRule, Finding

class UnsafeDeserializationRule(BaseRule):
    rule_id = "UNSAFE_DESERIALIZATION"
    severity = "MEDIUM"
    message = "Небезопасная десериализация данных"

    def check(self, file_path, lines, code):
        findings = []
        pattern = r"(pickle\.loads|yaml\.load)\s*\("
        for i, line in enumerate(lines):
            if re.search(pattern, line):
                findings.append(Finding(
                    file=file_path, line=i+1, column=1, rule_id=self.rule_id,
                    severity=self.severity, message=self.message, snippet=line.strip()
                ))
        return findings