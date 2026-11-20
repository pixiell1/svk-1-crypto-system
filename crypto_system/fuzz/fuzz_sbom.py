import json
import os
import tempfile
from hypothesis import given, settings, strategies as st
from core.sbom import SbomChecker

# Настраиваем стратегию: генерируем случайные словари/списки/строки
json_strategy = st.recursive(
    st.one_of(st.none(), st.booleans(), st.integers(), st.floats(), st.text()),
    lambda children: st.one_of(st.lists(children), st.dictionaries(st.text(), children)),
    max_leaves=10
)

@settings(max_examples=500, deadline=None)
@given(data=json_strategy)
def test_fuzz_sbom(data):
    """Фаззинг SBOM парсера с помощью hypothesis"""
    
    # Создаем временный файл и пишем туда случайный JSON
    fd, path = tempfile.mkstemp(suffix=".json")
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as f:
            json.dump(data, f)
            
        sbom = SbomChecker(path)
        
        # Вызываем наши методы. Они не должны падать с необработанными ошибками
        if sbom.load():
            sbom.check_required_fields()
            sbom.check_components_hashes()
            
    except Exception as e:
        # Если упало с ошибкой, печатаем данные, на которых это произошло
        print(f"❌ Найдено падение на данных: {data}")
        print(f"Ошибка: {type(e).__name__}: {e}")
        raise e
    finally:
        if os.path.exists(path):
            os.remove(path)

if __name__ == "__main__":
    print("Запуск фаззинга с помощью hypothesis...")
    test_fuzz_sbom()
    print("✅ Фаззинг завершен успешно, падений не найдено!")