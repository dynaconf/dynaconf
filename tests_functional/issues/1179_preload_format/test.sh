#!/bin/bash
python - <<'PY'
from dynaconf import Dynaconf

for option in ("preload", "settings_files"):
    settings = Dynaconf(
        environments=True, env="development", **{option: ["config.toml"]}
    )
    assert settings.service.address == "127.0.0.1:8080", option
PY
