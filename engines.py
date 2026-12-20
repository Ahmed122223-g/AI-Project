"""Load the standalone course modules without mixing same-named siblings."""
import importlib
import sys
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parent
DIR = {int(p.name[8:10]): p for p in ROOT.glob("project_*") if p.is_dir()}
engines = {}
for number, directory in sorted(DIR.items()):
    if number == 12:
        continue
    names = [p.stem for p in directory.glob("*.py") if p.stem not in {"gui", "main", "comparison", "tracer"}]
    previous = {name: sys.modules.pop(name, None) for name in names}
    sys.path.insert(0, str(directory))
    try:
        engines[number] = SimpleNamespace(**{name: importlib.import_module(name) for name in names})
    finally:
        sys.path.pop(0)
        for name, module in previous.items():
            sys.modules.pop(name, None)
            if module is not None:
                sys.modules[name] = module
