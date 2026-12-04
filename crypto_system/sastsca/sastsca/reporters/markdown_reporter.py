from datetime import datetime

def generate(findings, vulns, output_path):
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("# Отчет анализа безопасности\n\n")
        f.write(f"**Дата:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")

        f.write(f"## SAST (Проблемы в коде) — Найдено: {len(findings)}\n\n")
        if findings:
            f.write("| Файл | Строка | Правило | Критичность | Описание |\n")
            f.write("|---|---|---|---|---|\n")
            for item in findings:
                f.write(f"| `{item.file}` | {item.line} | {item.rule_id} | **{item.severity}** | {item.message} |\n")
        else:
            f.write("*Проблем не найдено.*\n")

        f.write("\n---\n\n")

        f.write(f"## SCA (Уязвимости в зависимостях) — Найдено: {len(vulns)}\n\n")
        if vulns:
            f.write("| Пакет | Версия | CVE/OSV | Критичность | Безопасная версия |\n")
            f.write("|---|---|---|---|---|\n")
            for item in vulns:
                f.write(f"| {item.package} | {item.version} | `{item.osv_id}` | **{item.severity}** | {item.fixed_version} |\n")
        else:
            f.write("*Уязвимых зависимостей не найдено.*\n")