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


def test_flash_ip_defaults_on_and_can_be_switched_off():
    assert Settings.from_env({}).flash_ip is True
    for value in ("0", "false", "No", "off"):
        assert Settings.from_env({"XMAS_FLASH_IP": value}).flash_ip is False
    assert Settings.from_env({"XMAS_FLASH_IP": "1"}).flash_ip is True
