import os
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "scripts"
sys.path.insert(0, str(SCRIPTS))


def run(*args, env=None, cwd=REPO):
    e = dict(os.environ)
    e.update(env or {})
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, cwd=cwd, env=e, timeout=120)


def text_files(root=REPO, exts=(".md", ".py", ".json", ".yaml", ".yml", ".txt", ".sh")):
    for p in sorted(root.rglob("*")):
        if ".git" in p.parts or ".source-check" in p.parts or "__pycache__" in p.parts:
            continue
        if p.is_file() and p.suffix in exts:
            yield p
