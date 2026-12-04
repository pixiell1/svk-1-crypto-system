from sastsca.rules import ALL_RULES

class Engine:
    def __init__(self, config):
        self.config = config
        self.disabled_rules = config.get("disabled_rules", [])
        
        # Отфильтровываем выключенные правила
        self.active_rules = [r for r in ALL_RULES if r.rule_id not in self.disabled_rules]

    def run(self, file_paths):
        all_findings = []
        for file_path in file_paths:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    lines = f.readlines()
                    code = "".join(lines)
                
                # Применяем каждое правило
                for rule in self.active_rules:
                    findings = rule.check(file_path, lines, code)
                    all_findings.extend(findings)
            except Exception as e:
                print(f"[!] Ошибка при чтении {file_path}: {e}")
                
        return all_findings