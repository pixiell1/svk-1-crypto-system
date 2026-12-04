import ast
from .base import BaseRule, Finding

class UnsafeEvalRule(BaseRule):
    rule_id = "UNSAFE_EVAL"
    severity = "HIGH"
    message = "Небезопасный вызов eval() или exec()"

    def check(self, file_path, lines, code):
        if not file_path.endswith(".py"):
            return []
            
        findings = []
        try:
            tree = ast.parse(code)
            for node in ast.walk(tree):
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                    if node.func.id in ("eval", "exec"):
                        findings.append(Finding(
                            file=file_path, line=node.lineno, column=node.col_offset,
                            rule_id=self.rule_id, severity=self.severity,
                            message=f"{self.message}: {node.func.id}",
                            snippet=lines[node.lineno-1].strip()
                        ))
        except SyntaxError:
            pass
        return findings