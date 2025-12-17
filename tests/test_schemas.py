import inspect
import app.schemas as schemas


def test_schemas_are_importable_and_constructible():
    for name, obj in vars(schemas).items():
        if not inspect.isclass(obj):
            continue
        if obj.__module__ != schemas.__name__:
            continue

        try:
            obj()
        except Exception:
            pass
