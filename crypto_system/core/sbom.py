import json
import hashlib
from pathlib import Path


class SbomChecker:
    def __init__(self, manifest_path: str):
        self.manifest_path = manifest_path
        self._data = {}

    def load(self) -> bool:
        try:
            with open(self.manifest_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, dict):
                self._data = {}
                return False

            self._data = data
            return True
        except Exception:
            self._data = {}
            return False

    def check_required_fields(self) -> bool:
        if not isinstance(self._data, dict):
            return False

        required = ["bomFormat", "specVersion", "components"]
        return all(k in self._data for k in required)

    def check_components_hashes(self, base_dir: str = ".") -> dict:
        results = {}

        if not isinstance(self._data, dict):
            return results

        components = self._data.get("components", [])
        if not isinstance(components, list):
            return results

        for comp in components:
            if not isinstance(comp, dict):
                continue

            name = comp.get("name")
            comp_type = comp.get("type", "")
            hashes = comp.get("hashes", [])

            if not name:
                continue

            # Библиотеки и компоненты без хэшей не проверяем
            if comp_type == "library" or not hashes or not isinstance(hashes, list):
                continue

            expected = None
            for h in hashes:
                if isinstance(h, dict) and h.get("alg") == "SHA-256":
                    expected = h.get("content")
                    break

            if not expected:
                continue

            file_path = Path(base_dir) / name

            if not file_path.exists():
                results[name] = False
                continue

            h = hashlib.sha256()
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(8192), b""):
                    h.update(chunk)

            results[name] = (h.hexdigest() == expected)

        return results