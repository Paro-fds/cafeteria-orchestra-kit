import pytest

from tests.support import TestDatabaseConfigError, resolve_test_database_url

GOOD = "postgresql+psycopg://u:motdepasse-secret@127.0.0.1:5432/cafeteria_test"


def _dotenv(tmp_path, content):
    path = tmp_path / ".env"
    path.write_text(content, encoding="utf-8")
    return path


def test_reads_the_url_from_dotenv(tmp_path):
    assert resolve_test_database_url({}, _dotenv(tmp_path, f"TEST_DATABASE_URL={GOOD}\n")) == GOOD


def test_shell_has_priority_over_dotenv(tmp_path):
    other = GOOD.replace("cafeteria_test", "autre_test")
    path = _dotenv(tmp_path, f"TEST_DATABASE_URL={GOOD}\n")

    assert resolve_test_database_url({"TEST_DATABASE_URL": other}, path) == other


def test_missing_everywhere_fails_clearly(tmp_path):
    with pytest.raises(TestDatabaseConfigError, match="TEST_DATABASE_URL"):
        resolve_test_database_url({}, tmp_path / ".env")


def test_never_falls_back_to_the_development_database(tmp_path):
    path = _dotenv(tmp_path, "DATABASE_URL=postgresql+psycopg://u:p@127.0.0.1/cafeteria_test\n")

    with pytest.raises(TestDatabaseConfigError):
        resolve_test_database_url({"DATABASE_URL": GOOD}, path)


def test_database_name_must_contain_test(tmp_path):
    with pytest.raises(TestDatabaseConfigError, match="test"):
        resolve_test_database_url({"TEST_DATABASE_URL": GOOD.replace("cafeteria_test", "cafeteria")}, tmp_path / ".env")


@pytest.mark.parametrize(
    "bad",
    [
        "postgresql+psycopg://cafeteria:LEAKMARKfactice",
        "postgresql+psycopg://cafeteria:fact@LEAKMARKfin@127.0.0.1/x_test",
        "postgresql+psycopg://cafeteria:LEAKMARKfactice@/x_test",
    ],
)
def test_malformed_url_is_rejected_without_leaking(tmp_path, bad):
    with pytest.raises(TestDatabaseConfigError) as error:
        resolve_test_database_url({"TEST_DATABASE_URL": bad}, tmp_path / ".env")

    assert "LEAKMARK" not in str(error.value)
