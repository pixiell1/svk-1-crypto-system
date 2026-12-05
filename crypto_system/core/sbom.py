import json
from pathlib import Path

class SbomChecker:
    def __init__(self, manifest_path: str):
        self.manifest_path = manifest_path
        self._data = {}

    def load(self) -> bool:
        try:
            with open(self.manifest_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                
                # ЗАЩИТА ОТ ФАЗЗИНГА: проверяем, что это словарь
                if not isinstance(data, dict):
                    self._data = {}
                    return False
                    
                self._data = data
            return True
        except Exception:
            self._data = {}
            return False

    def check_required_fields(self) -> bool:
        # ЗАЩИТА: проверяем тип перед проверкой ключей
        if not isinstance(self._data, dict):
            return False
            
        required = ["bomFormat", "specVersion", "components"]
        return all(k in self._data for k in required)

    def check_components_hashes(self, base_dir: str = ".") -> dict:
        results = {}
        
        # ЗАЩИТА: проверяем тип перед вызовом .get()
        if not isinstance(self._data, dict):
            return results

        for comp in self._data.get("components", []):
            # Если вдруг внутри списка компонентов оказался не словарь, а строка
            if not isinstance(comp, dict):
                continue

            name = comp.get("name")
            version = comp.get("version")
            hashes = comp.get("hashes", [])
            
            if not hashes:
                results[name] = False
                continue
                
            expected = next((h["content"] for h in hashes if isinstance(h, dict) and h.get("alg") == "SHA-256"), None)
            if not expected:
                results[name] = False
                continue
                
            file_path = Path(base_dir) / name
            if not file_path.exists():
                results[name] = False
                continue

            import hashlib
            h = hashlib.sha256()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(8192), b""):
                    h.update(chunk)
            results[name] = (h.hexdigest() == expected)

        return results