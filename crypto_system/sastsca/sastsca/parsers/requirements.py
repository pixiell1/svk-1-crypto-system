import os
import re

def parse_requirements(path):
    """Парсит requirements.txt и возвращает список зависимостей"""
    req_file = os.path.join(path, "requirements.txt")
    deps = []
    
    if not os.path.exists(req_file):
        return deps

    with open(req_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#"):
                # Ищем формат пакет==версия
                match = re.match(r"([a-zA-Z0-9_\-]+)==([0-9\.]+)", line)
                if match:
                    deps.append({"name": match.group(1), "version": match.group(2)})
    return deps