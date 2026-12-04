from dataclasses import dataclass, asdict

@dataclass
class Finding:
    file: str
    line: int
    column: int
    rule_id: str
    severity: str
    message: str
    snippet: str

    def to_dict(self):
        return asdict(self)

class BaseRule:
    rule_id = "BASE"
    severity = "LOW"
    message = "Базовое правило"

    def check(self, file_path: str, lines: list[str], code: str) -> list[Finding]:
        """Метод для переопределения в дочерних классах"""
        return []