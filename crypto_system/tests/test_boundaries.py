import pytest
from unittest.mock import patch
from core.users import UserManager, MAX_ATTEMPTS
from core.sbom import SbomChecker

# ==========================================
# 4.1. ГРАНИЦЫ ЧИСЛОВЫХ ЗНАЧЕНИЙ (Попытки входа)
# ==========================================

@pytest.fixture
def mock_users_file(tmp_path):
    temp_file = tmp_path / "test_users.json"
    with patch("core.users.USERS_FILE", str(temp_file)):
        yield str(temp_file)

def test_rate_limit_boundaries(mock_users_file):
    """Тест: проверяем границы блокировки (3 попытки)"""
    um = UserManager()
    
    # Попытка 1 (чуть ниже границы)
    assert um.authenticate("admin", "wrong") is False
    assert um.check_block("admin")[0] is False
    
    # Попытка 2 (ниже границы)
    assert um.authenticate("admin", "wrong") is False
    assert um.check_block("admin")[0] is False
    
    # Попытка 3 (ДОСТИГНУТА ГРАНИЦА - блокировка)
    assert um.authenticate("admin", "wrong") is False
    is_blocked, _ = um.check_block("admin")
    assert is_blocked is True  # Должен быть заблокирован
    
    # Попытка 4 (выше границы) - даже с правильным паролем не пустит
    assert um.authenticate("admin", "admin123") is False
    assert um.check_block("admin")[0] is True

# ==========================================
# 4.2. КРАЕВЫЕ ЗНАЧЕНИЯ ДЛЯ СТРОК И КОЛЛЕКЦИЙ
# ==========================================

@pytest.mark.parametrize("username_len", [
    0,    # Пустая строка
    1,    # Один символ
    255,  # Длинная строка
])
def test_username_lengths(mock_users_file, username_len):
    """Тест: логины разной длины (система не должна падать)"""
    um = UserManager()
    test_user = "a" * username_len
    # Просто проверяем, что авторизация несуществующего юзера возвращает False
    assert um.authenticate(test_user, "password") is False

def test_empty_sbom_components():
    """Тест: SBOM файл с пустым списком компонентов"""
    sbom_data = {
        "bomFormat": "CycloneDX",
        "specVersion": "1.4",
        "components": []  # Пустой список
    }
    
    checker = SbomChecker("dummy.json")
    checker._data = sbom_data # Подставляем данные напрямую
    
    # Проверка полей должна пройти
    assert checker.check_required_fields() is True
    # Список хэшей пустой, значит метод вернет пустой словарь
    assert checker.check_components_hashes() == {}