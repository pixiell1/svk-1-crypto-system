import argparse
import sys
import yaml
import os

from sastsca.walker import Walker
from sastsca.engine import Engine
from sastsca.sca import scan_dependencies
from sastsca.reporters import json_reporter, markdown_reporter

EXIT_OK = 0
EXIT_VULNS = 1
EXIT_ERROR = 2

SEVERITY_LEVELS = {"LOW": 1, "MEDIUM": 2, "MODERATE": 2, "HIGH": 3, "CRITICAL": 4, "UNKNOWN": 0}

def load_config(path=".sastsca.yml"):
    default_cfg = {"exclude_paths": [], "disabled_rules": [], "severity_threshold": "HIGH"}
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f) or default_cfg
    return default_cfg

def main():
    parser = argparse.ArgumentParser(description="SAST & SCA Scanner")
    parser.add_argument("scan", help="Команда сканирования")
    parser.add_argument("--path", required=True, help="Путь к папке проекта")
    parser.add_argument("--format", choices=["json", "md"], default="md", help="Формат отчета")
    parser.add_argument("--fail-on", choices=["low", "medium", "high", "critical"], default="high", help="Порог падения")
    
    args = parser.parse_args()

    if args.scan != "scan":
        parser.print_help()
        sys.exit(EXIT_ERROR)

    config = load_config()
    config["severity_threshold"] = args.fail_on.upper()

    print(f"[*] Сканирование: {args.path}")
    
    try:
        # 1. SAST (Поиск в коде)
        walker = Walker(args.path, config)
        files = walker.get_files()
        
        engine = Engine(config)
        findings = engine.run(files)
        print(f"[+] Найдено проблем в коде: {len(findings)}")

        # 2. SCA (Поиск в зависимостях)
        vulns = scan_dependencies(args.path, config)
        print(f"[+] Найдено уязвимых зависимостей: {len(vulns)}")

        # 3. Генерация отчета
        report_file = f"report.{args.format}"
        if args.format == "json":
            json_reporter.generate(findings, vulns, report_file)
        else:
            markdown_reporter.generate(findings, vulns, report_file)
        print(f"[*] Отчет сохранен: {report_file}")

        # 4. Проверка Exit Code
        threshold = SEVERITY_LEVELS.get(args.fail_on.upper(), 3)
        has_critical = any(SEVERITY_LEVELS.get(f.severity, 0) >= threshold for f in findings) or \
                       any(SEVERITY_LEVELS.get(v.severity, 0) >= threshold for v in vulns)

        if has_critical:
            print(f"[-] Найдены уязвимости выше порога {args.fail_on.upper()}.")
            sys.exit(EXIT_VULNS)
        else:
            print("[+] Уязвимостей выше порога не найдено.")
            sys.exit(EXIT_OK)

    except Exception as e:
        print(f"[!] Ошибка: {e}")
        sys.exit(EXIT_ERROR)

if __name__ == "__main__":
    main()