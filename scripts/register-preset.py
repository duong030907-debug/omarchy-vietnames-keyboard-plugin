#!/usr/bin/env python3
"""Add only the missing native input preset; preserve all other entries."""
import json
import os
from pathlib import Path
import sys
import tempfile

def register(path):
    path = Path(path).resolve()
    original = path.read_text()
    data = json.loads(original)
    if "unikey" in data:
        return False
    data["unikey"] = {"label": "Vietnamese (Unikey)", "packages": ["fcitx5-unikey"], "font": ""}
    fd, name = tempfile.mkstemp(prefix=".vn-preset-", dir=path.parent)
    try:
        with os.fdopen(fd, "w") as stream:
            stream.write(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        st = path.stat()
        os.chmod(name, st.st_mode & 0o777)
        if os.geteuid() == 0:
            os.chown(name, st.st_uid, st.st_gid)
        os.replace(name, path)
    finally:
        if os.path.exists(name):
            os.unlink(name)
    return True

if __name__ == "__main__":
    register(sys.argv[1])
