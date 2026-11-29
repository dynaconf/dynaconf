from dynaconf.loaders.py_loader import get_module


class Obj:
    def find_file(self, filename, **kwargs):
        return filename


def test_module_name_keeps_full_stem(tmp_path):
    settings_file = tmp_path / "happy.py"
    settings_file.write_text("VALUE = 1\n", encoding="utf-8")

    mod, loaded_from = get_module(Obj(), str(settings_file))

    assert loaded_from == "filename"
    assert mod.__name__ == str(settings_file.with_suffix(""))
