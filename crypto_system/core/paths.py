import sys
from pathlib import Path

def get_base_path() -> Path:
    """
    Возвращает папку, где лежат файлы программы.
    Для .exe — папка рядом с .exe.
    Для скрипта — корень проекта.
    """
    if getattr(sys, 'frozen', False):
        return Path(sys.executable).parent.resolve()
    return Path(__file__).parent.parent.resolve()