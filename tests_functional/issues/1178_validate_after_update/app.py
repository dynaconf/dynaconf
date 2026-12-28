from dynaconf import Dynaconf
from dynaconf import Validator

settings = Dynaconf()
settings.validators.register(Validator("HOST", must_exist=True))
settings.update({"HOST": "example.test"}, validate=True)

assert settings.HOST == "example.test"
