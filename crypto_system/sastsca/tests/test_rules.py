from sastsca.rules.unsafe_eval import UnsafeEvalRule
from sastsca.rules.hardcoded_secret import HardcodedSecretRule

def test_unsafe_eval_rule():
    rule = UnsafeEvalRule()
    lines = ['eval("2+2")\n']
    findings = rule.check("test.py", lines, "".join(lines))
    assert len(findings) == 1
    assert findings[0].rule_id == "UNSAFE_EVAL"

def test_hardcoded_secret_rule():
    rule = HardcodedSecretRule()
    lines = ['password = "super_secret_123"\n']
    findings = rule.check("test.py", lines, "".join(lines))
    assert len(findings) == 1
    assert findings[0].rule_id == "HARDCODED_SECRET"