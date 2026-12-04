import re
from .base import BaseRule, Finding

class WeakCryptoRule(BaseRule):
    rule_id = "WEAK_CRYPTO"
    severity = "MEDIUM"
    message = "Использование устаревшего криптоалгоритма"

    def check(self, file_path, lines, code):
        findings = []
        pattern = r"(hashlib\.md5|hashlib\.sha1|Crypto\.Cipher\.DES)"
        for i, line in enumerate(lines):
            if re.search(pattern, line):
                findings.append(Finding(
                    file=file_path, line=i+1, column=1, rule_id=self.rule_id,
                    severity=self.severity, message=self.message, snippet=line.strip()
                ))
        return findings