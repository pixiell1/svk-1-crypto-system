# build.spec
# -*- mode: python ; coding: utf-8 -*-

a = Analysis(
    ['main.py'],
    pathex=[],
    binaries=[],
    datas=[
        # Сюда перечисляем файлы, которые должны лежать рядом с exe
        ('config.json', '.'),
        ('users.json', '.'),
        # ('icon.ico', '.'), # Раскомментируй, если есть иконка
    ],
    hiddenimports=[
        # Скрытые импорты для PySide6 и cryptography (иногда нужны)
        'cryptography.hazmat.primitives.asymmetric.ec',
        'cryptography.hazmat.primitives.hashes',
        'cryptography.hazmat.primitives.serialization',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='SVK-1',          # Имя итогового файла
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,         # False = не открывать черное окно консоли
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)