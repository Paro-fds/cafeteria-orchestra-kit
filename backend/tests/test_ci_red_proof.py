"""Test volontairement casse : preuve que la CI bloque la fusion (US-016). Ne jamais fusionner."""


def test_ci_must_fail() -> None:
    assert 1 + 1 == 3
