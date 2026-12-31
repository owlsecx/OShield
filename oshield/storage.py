from __future__ import annotations

import json
import os
import tempfile
from typing import Any

def atomic_write_json(path: str, obj: Any):
    d = os.path.dirname(os.path.abspath(path)) or "."
    os.makedirs(d, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp_", suffix=".json", dir=d)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            json.dump(obj, f, indent=2, ensure_ascii=False)
        os.replace(tmp, path)
    except Exception:
        try:
            os.remove(tmp)
        except Exception:
            pass
        raise

def load_json(path: str, default: Any) -> Any:
    """The default if there is no such file. A damaged file is an error: the
    learned profiles must not be replaced by empty ones in silence."""
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except FileNotFoundError:
        return default
    except (OSError, ValueError) as e:
        raise ValueError(f"{path} cannot be read: {e}")
    if not isinstance(data, type(default)):
        raise ValueError(f"{path} is not a file of OShield")
    return data
