import json

class JSONEncodeError(TypeError):
    pass

class JSONDecodeError(ValueError):
    pass

def __getattr__(name: str):
    if name.startswith("OPT_"):
        return 1
    raise AttributeError(f"module 'orjson' has no attribute '{name}'")

def dumps(obj, default=None, option=None) -> bytes:
    return json.dumps(obj, default=default or str).encode("utf-8")

def loads(data) -> object:
    if isinstance(data, bytes):
        data = data.decode("utf-8")
    return json.loads(data)
