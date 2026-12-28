from pathlib import Path

from dynaconf import Dynaconf

settings_file = Path(__file__).with_name("settings.toml")
settings = Dynaconf(settings_files=[settings_file])

assert type(settings.POLL_INTERVAL) is int
assert settings.POLL_INTERVAL == 300
assert type(settings.POLL_RATE) is float
assert settings.POLL_RATE == 1 / 300
assert settings.POLL_INTERVAL_STRING == "300"
