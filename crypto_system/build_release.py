import json
import hashlib
import shutil
import subprocess
import sys
from pathlib import Path
from datetime import datetime

from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives import hashes, serialization


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            h.update(chunk)
    return h.hexdigest()


def run_pyinstaller():
    print("[1/5] Сборка .exe через PyInstaller...")
    cmd = [sys.executable, "-m", "PyInstaller", "build.spec", "--noconfirm"]
    result = subprocess.run(cmd)
    if result.returncode != 0:
        raise RuntimeError("PyInstaller завершился с ошибкой")


def copy_support_files(dist_dir: Path):
    print("[2/5] Копирование файлов конфигурации рядом с .exe...")
    files = ["config.json", "version.json", "ui_theme.json"]
    for name in files:
        src = Path(name)
        if src.exists():
            shutil.copy2(src, dist_dir / name)
            print(f"    + {name}")
        else:
            print(f"    ! {name} не найден — пропуск")


def build_manifest_and_sign(dist_dir: Path):
    print("[3/5] Генерация manifest.json и подписи ЭЦП...")

    # Какие файлы включаем в манифест
    candidates = [
        "SVK-1.exe",
        "config.json",
        "version.json",
        "ui_theme.json",
    ]

    file_hashes = {}
    for name in candidates:
        p = dist_dir / name
        if p.exists():
            file_hashes[name] = sha256_file(p)
            print(f"    {name}: {file_hashes[name][:16]}...")

    if not file_hashes:
        raise RuntimeError("Нет файлов для манифеста в папке dist")

    manifest_data = {
        "version": "2.1.3",
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "files": file_hashes,
    }
    manifest_bytes = json.dumps(manifest_data, indent=2, ensure_ascii=False).encode("utf-8")

    # Генерируем ключ ECDSA и подпись
    private_key = ec.generate_private_key(ec.SECP256R1())
    public_key = private_key.public_key()

    signature = private_key.sign(manifest_bytes, ec.ECDSA(hashes.SHA256()))

    (dist_dir / "manifest.json").write_bytes(manifest_bytes)
    (dist_dir / "manifest.sig").write_bytes(signature)
    (dist_dir / "public_key.pem").write_bytes(
        public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo,
        )
    )
    print("    manifest.json, manifest.sig, public_key.pem созданы")


def build_sbom(dist_dir: Path):
    print("[4/5] Генерация sbom.json (CycloneDX)...")

    candidates = ["SVK-1.exe", "config.json", "version.json", "ui_theme.json"]
    components = []

    for name in candidates:
        p = dist_dir / name
        if not p.exists():
            continue
        components.append({
            "type": "file",
            "name": name,
            "version": "2.1.3",
            "hashes": [
                {"alg": "SHA-256", "content": sha256_file(p)}
            ],
        })

    # Добавляем описание библиотек (без проверки хэшей, просто состав)
    components.extend([
        {"type": "library", "name": "PySide6", "version": "6.x"},
        {"type": "library", "name": "cryptography", "version": "42+"},
    ])

    sbom = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.4",
        "version": 1,
        "metadata": {
            "timestamp": datetime.now().isoformat() + "Z",
            "component": {
                "name": "SVK-1",
                "version": "2.1.3",
                "type": "application",
            },
        },
        "components": components,
    }

    (dist_dir / "sbom.json").write_text(
        json.dumps(sbom, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"    sbom.json создан ({len(components)} компонентов)")


def main():
    dist_dir = Path("dist")
    if not dist_dir.exists():
        raise RuntimeError("Папка dist не найдена — сначала должен пройти PyInstaller")

    copy_support_files(dist_dir)
    build_manifest_and_sign(dist_dir)
    build_sbom(dist_dir)

    print("\n[5/5] Готово. Содержимое dist/:")
    for p in sorted(dist_dir.iterdir()):
        print(f"    {p.name}")


if __name__ == "__main__":
    run_pyinstaller()
    main()