import pytest

from rpi_xmas.common.config import Settings


def test_defaults():
    assert Settings.from_env({}) == Settings()


def test_reads_env():
    env = {"XMAS_BRIGHTNESS": "0.2", "XMAS_INTERVAL": "1", "XMAS_PATTERN": " Rainbow "}
    assert Settings.from_env(env) == Settings(0.2, 1.0, "rainbow")


@pytest.mark.parametrize("env", [{"XMAS_BRIGHTNESS": "2"}, {"XMAS_INTERVAL": "0"}])
def test_rejects_bad_values(env):
    with pytest.raises(ValueError):
        Settings.from_env(env)
