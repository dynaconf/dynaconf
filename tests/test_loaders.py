import importlib
from pathlib import Path
from textwrap import dedent

import pytest

from dynaconf import Dynaconf

pytestmark = pytest.mark.usefixtures("no_deprecations")


@pytest.fixture
def file_factory(tmp_path: Path):
    """Fixture to create a file in pytest tmpdir."""

    def create_file(filename: str, content: str) -> str:
        filepath = tmp_path / filename
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(dedent(content))
        return str(filepath.absolute())

    return create_file


@pytest.mark.parametrize("silent", [True, False])
@pytest.mark.parametrize(
    "filename", ["f.yml", "f.toml", "f.ini", "f.py", "f.json"]
)
def test_loaders_raise_on_syntax_error(file_factory, filename, silent):
    """When dynaconf tries to load a file with syntax error, an error is raised."""
    # invalid syntax for any file format
    filepath = file_factory(filename, "asdf")

    # assert on initialization
    with pytest.raises(Exception):
        settings = Dynaconf(settings_files=filepath, silent=silent)
        settings.as_dict()

    # assert on explicit load call
    settings = Dynaconf()
    with pytest.raises(Exception):
        settings.load_file(path=filepath, silent=silent)


@pytest.mark.parametrize(
    "filename, content",
    [
        (
            "settings.toml",
            """
            [default]
            db = { host = "localhost", port = 5432 }

            [development]
            debug = true
            db = { host = "devdb", dynaconf_merge = true }
            """,
        ),
        (
            "settings.yaml",
            """
            default:
              db:
                host: localhost
                port: 5432
            development:
              debug: true
              db:
                host: devdb
                dynaconf_merge: true
            """,
        ),
        (
            "settings.json",
            """
            {
              "default": {"db": {"host": "localhost", "port": 5432}},
              "development": {
                "debug": true,
                "db": {"host": "devdb", "dynaconf_merge": true}
              }
            }
            """,
        ),
    ],
)
def test_write_preserves_nested_merge_tokens(file_factory, filename, content):
    filepath = file_factory(filename, content)
    loader = importlib.import_module(
        f"dynaconf.loaders.{Path(filename).suffix[1:]}_loader"
    )

    loader.write(filepath, {"development": {"NEWKEY": 42}})

    assert "dynaconf_merge" in Path(filepath).read_text()
    settings = Dynaconf(settings_files=[filepath], environments=True)
    assert settings.DB["host"] == "devdb"
    assert settings.DB["port"] == 5432
    assert settings.NEWKEY == 42


def test_write_preserves_list_merge_tokens(file_factory):
    filepath = file_factory(
        "settings.toml",
        """
        [default]
        items = ["first"]

        [development]
        items = ["second", "dynaconf_merge"]
        """,
    )
    loader = importlib.import_module("dynaconf.loaders.toml_loader")

    loader.write(filepath, {"development": {"NEWKEY": 42}})

    assert "dynaconf_merge" in Path(filepath).read_text()
    settings = Dynaconf(settings_files=[filepath], environments=True)
    assert settings.ITEMS == ["first", "second"]
    assert settings.NEWKEY == 42


def test_py_write_preserves_merge_tokens(file_factory):
    filepath = file_factory(
        "settings.py",
        'DB = {"host": "devdb", "dynaconf_merge": True}\n',
    )
    loader = importlib.import_module("dynaconf.loaders.py_loader")

    loader.write(filepath, {"NEWKEY": 42})

    assert "dynaconf_merge" in Path(filepath).read_text()
