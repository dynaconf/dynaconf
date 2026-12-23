from __future__ import annotations

import os

from dynaconf import Dynaconf
from dynaconf import Validator

DEFAULT = "output.kml"


def load(*validators, **options):
    return Dynaconf(
        settings_file="settings.yaml", validators=validators, **options
    )


def default_on_empty_string(name):
    """The workaround documented in docs/validation.md"""
    return Validator(
        name,
        when=Validator(name, eq=""),
        cast=lambda value: DEFAULT,
        default=DEFAULT,
    )


# The workaround replaces an empty string and a missing key, nothing else.
settings = load(
    default_on_empty_string("output.empty_string"),
    default_on_empty_string("output.missing"),
    default_on_empty_string("output.filled"),
    default_on_empty_string("output.none"),
)
assert settings.output.empty_string == DEFAULT, settings.output
assert settings.output.missing == DEFAULT, settings.output
assert settings.output.filled == "custom.kml", settings.output
assert settings.output.none is None, settings.output

# apply_default_on_none applies to None only, an empty string is kept.
validators = [
    Validator("output.empty_string", default=DEFAULT),
    Validator("output.none", default=DEFAULT),
]
settings = load(*validators)
assert settings.output.empty_string == "", settings.output
assert settings.output.none is None, settings.output

settings = load(*validators, apply_default_on_none=True)
assert settings.output.empty_string == "", settings.output
assert settings.output.none == DEFAULT, settings.output

# The same option set by its environment variable.
os.environ["APPLY_DEFAULT_ON_NONE_FOR_DYNACONF"] = "true"
settings = load(*validators)
assert settings.output.empty_string == "", settings.output
assert settings.output.none == DEFAULT, settings.output
