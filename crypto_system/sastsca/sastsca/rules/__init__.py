from .hardcoded_secret import HardcodedSecretRule
from .unsafe_eval import UnsafeEvalRule
from .sql_injection import SqlInjectionRule
from .unsafe_deserialization import UnsafeDeserializationRule
from .weak_crypto import WeakCryptoRule

# Список всех доступных правил
ALL_RULES = [
    HardcodedSecretRule(),
    UnsafeEvalRule(),
    SqlInjectionRule(),
    UnsafeDeserializationRule(),
    WeakCryptoRule()
]