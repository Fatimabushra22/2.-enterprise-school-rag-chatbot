import pickle

class MsgpackEncodeError(Exception):
    pass

class MsgpackDecodeError(Exception):
    pass

class Ext:
    def __init__(self, tag, data):
        self.tag = tag
        self.data = data

def __getattr__(name: str):
    if name.startswith("OPT_"):
        return 1
    raise AttributeError(f"module 'ormsgpack' has no attribute '{name}'")

def packb(obj, default=None, option=None):
    return pickle.dumps(obj)

def unpackb(data, ext_hook=None, option=None):
    return pickle.loads(data)
