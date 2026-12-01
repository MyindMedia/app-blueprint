#!/usr/bin/env python3
"""Saved default stack for the app-blueprint skill.

    stack.py show                  print the saved default (or say none is saved)
    stack.py presets               list the presets that ship with the skill
    stack.py use <preset>          save a preset as the default
    stack.py set layer=value ...   change layers of the saved default (creates it if absent)
    stack.py json                  print the saved default as JSON
    stack.py path                  print where the default is stored

The default lives outside the skill folder so updating the skill never wipes it:
~/.config/app-blueprint/stack.json, or $APP_BLUEPRINT_HOME/stack.json when that is set.
The path is fixed on purpose (it ignores XDG_CONFIG_HOME) so every shell and app finds the same file.
Standard library only.
"""
import json
import os
import sys
from pathlib import Path

PRESETS_FILE = Path(__file__).resolve().parent.parent / "assets" / "stack-presets.json"


def home() -> Path:
    if os.environ.get("APP_BLUEPRINT_HOME"):
        return Path(os.environ["APP_BLUEPRINT_HOME"]).expanduser()
    return Path.home() / ".config" / "app-blueprint"


def store() -> Path:
    return home() / "stack.json"


def load_presets() -> dict:
    return json.loads(PRESETS_FILE.read_text())


def load_default():
    p = store()
    if not p.exists():
        return None
    return json.loads(p.read_text())


def save_default(data: dict) -> None:
    p = store()
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(data, indent=2) + "\n")


def print_stack(stack: dict, layers: list) -> None:
    width = max(len(layer) for layer in layers)
    extra = [k for k in stack if k not in layers and k not in ("label", "based_on")]
    for layer in layers + extra:
        print(f"  {layer.ljust(width)}  {stack.get(layer, 'not set')}")


def cmd_show() -> int:
    stack = load_default()
    layers = load_presets()["layers"]
    if stack is None:
        print("no default saved")
        print("Run `stack.py presets`, then `stack.py use <preset>` or `stack.py set layer=value ...`.")
        return 0
    label = stack.get("label") or stack.get("based_on") or "custom"
    print(f"Default stack ({label}) from {store()}")
    print_stack(stack, layers)
    return 0


def cmd_presets() -> int:
    data = load_presets()
    for name, preset in data["presets"].items():
        print(f"{name}: {preset.get('label', '')}")
        print_stack(preset, data["layers"])
        print()
    return 0


def cmd_use(name: str) -> int:
    data = load_presets()
    if name not in data["presets"]:
        print(f"unknown preset '{name}'. Known: {', '.join(data['presets'])}", file=sys.stderr)
        return 2
    stack = dict(data["presets"][name])
    stack["based_on"] = name
    save_default(stack)
    print(f"saved preset '{name}' as the default")
    return cmd_show()


def cmd_set(pairs: list) -> int:
    if not pairs:
        print("usage: stack.py set layer=value [layer=value ...]", file=sys.stderr)
        return 2
    stack = load_default() or {}
    for pair in pairs:
        if "=" not in pair:
            print(f"expected layer=value, got '{pair}'", file=sys.stderr)
            return 2
        key, value = pair.split("=", 1)
        key, value = key.strip().lower(), value.strip()
        if not key or not value:
            print(f"expected layer=value, got '{pair}'", file=sys.stderr)
            return 2
        stack[key] = value
    if stack.get("based_on"):
        stack["label"] = f"{stack['based_on']}, customized"
    save_default(stack)
    return cmd_show()


def main(argv: list) -> int:
    if len(argv) < 2 or argv[1] in ("-h", "--help", "help"):
        print(__doc__)
        return 0
    cmd = argv[1]
    if cmd == "show":
        return cmd_show()
    if cmd == "presets":
        return cmd_presets()
    if cmd == "use" and len(argv) == 3:
        return cmd_use(argv[2])
    if cmd == "set":
        return cmd_set(argv[2:])
    if cmd == "json":
        print(json.dumps(load_default() or {}, indent=2))
        return 0
    if cmd == "path":
        print(store())
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv))
