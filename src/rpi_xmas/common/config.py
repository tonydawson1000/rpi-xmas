"""Settings from environment variables, loaded from the gitignored `.env` by systemd."""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    brightness: float = 0.5
    interval: float = 0.1
    pattern: str = "twinkle"  # tinsel only: a name from rpi_xmas.patterns.PATTERNS
    port: int = 5000  # tinsel only: the phone remote's web port

    @classmethod
    def from_env(cls, env: dict[str, str] | None = None) -> "Settings":
        env = os.environ if env is None else env
        brightness = float(env.get("XMAS_BRIGHTNESS", cls.brightness))
        interval = float(env.get("XMAS_INTERVAL", cls.interval))
        if not 0.0 <= brightness <= 1.0:
            raise ValueError(f"XMAS_BRIGHTNESS must be between 0 and 1, got {brightness}")
        if interval <= 0:
            raise ValueError(f"XMAS_INTERVAL must be positive, got {interval}")
        pattern = env.get("XMAS_PATTERN", cls.pattern).strip().lower()
        port = int(env.get("XMAS_PORT", cls.port))
        return cls(brightness=brightness, interval=interval, pattern=pattern, port=port)
