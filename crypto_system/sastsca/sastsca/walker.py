import os
import fnmatch

class Walker:
    def __init__(self, root_path, config):
        self.root_path = root_path
        self.exclude_paths = config.get("exclude_paths", [])
        self.gitignore_patterns = self._load_gitignore()

    def _load_gitignore(self):
        patterns = []
        gitignore_path = os.path.join(self.root_path, ".gitignore")
        if os.path.exists(gitignore_path):
            with open(gitignore_path, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#"):
                        patterns.append(line)
        return patterns

    def _is_ignored(self, path):
        # Проверка на исключенные папки
        for exclude in self.exclude_paths:
            if exclude in path.split(os.sep):
                return True
        # Проверка на .gitignore
        for pattern in self.gitignore_patterns:
            if fnmatch.fnmatch(path, pattern) or fnmatch.fnmatch(os.path.basename(path), pattern):
                return True
        return False

    def get_files(self):
        """Возвращает список путей к файлам .py и .js"""
        target_files = []
        for root, dirs, files in os.walk(self.root_path):
            # Исключаем папки
            dirs[:] = [d for d in dirs if not self._is_ignored(os.path.join(root, d))]
            
            for file in files:
                if file.endswith((".py", ".js")):
                    full_path = os.path.join(root, file)
                    if not self._is_ignored(full_path):
                        target_files.append(full_path)
        return target_files