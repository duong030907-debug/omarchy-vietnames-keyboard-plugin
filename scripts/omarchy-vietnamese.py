#!/usr/bin/env python3
"""Native Fcitx5 Unikey config and Omarchy menu extension."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

HOME = Path.home()
CONFIG = Path(os.getenv("XDG_CONFIG_HOME") or HOME / ".config")
F5 = CONFIG / "fcitx5"
MENU = CONFIG / "omarchy/extensions/omarchy-menu.jsonc"
ID = "setup.keyboard.vietnamese"
ENTRY = {
    "icon": "",
    "label": "Vietnamese Typing Method",
    "description": "Change Unikey typing between Telex and VNI",
    "action": "omarchy-vietnamese choose",
}

def atomic(path, text):
    path = path.resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists() and path.read_text() == text:
        return
    mode = path.stat().st_mode & 0o777 if path.exists() else 0o644
    fd, tmp = tempfile.mkstemp(prefix=".vn-input-", dir=path.parent)
    try:
        with os.fdopen(fd, "w") as stream:
            stream.write(text)
        os.chmod(tmp, mode)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)

def set_option(data, name, value):
    pat = re.compile(r"(?m)^" + re.escape(name) + r"=.*$")
    if pat.search(data):
        return pat.sub(lambda _: name + "=" + value, data)
    return data.rstrip() + ("\n" if data.strip() else "") + name + "=" + value + "\n"

def set_hotkeys(data):
    # Fcitx5 modifier-only shortcuts for Ctrl+Alt in either press order.
    block = ("[Hotkey/TriggerKeys]\n"
             "0=Control+Alt_L\n1=Alt+Control_L\n"
             "2=Control+Alt_R\n3=Alt+Control_R\n\n")
    pat = re.compile(r"(?ms)^\[Hotkey/TriggerKeys\]\n.*?(?=^\[|\Z)")
    if pat.search(data):
        return pat.sub(lambda _: block, data, count=1)
    return data.rstrip() + ("\n\n" if data.strip() else "") + block

def apply(mode):
    if mode not in ("Telex", "VNI"):
        raise ValueError("Typing method must be Telex or VNI")
    path = F5 / "conf/unikey.conf"
    data = path.read_text() if path.exists() else ""
    # UkInputMethod is an enum: UkTelex=0, UkVNI=1
    atomic(path, set_option(data, "InputMethod", "0" if mode == "Telex" else "1"))
    subprocess.run(["fcitx5-remote", "-r"], check=True)
    print("Vietnamese typing style: " + mode)

def install_keys():
    global_config = F5 / "config"
    data = global_config.read_text() if global_config.exists() else ""
    atomic(global_config, set_hotkeys(data))
    subprocess.run(["fcitx5-remote", "-r"], check=True)

def choose():
    result = subprocess.run(
        ["omarchy-menu-select", "Vietnamese typing method", "Telex", "VNI"],
        text=True, capture_output=True,
    )
    if result.returncode == 1:
        return
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Cannot open Omarchy picker")
    apply(result.stdout.strip())
    root = os.environ.get("OMARCHY_PATH", "")
    native = Path(root) / "default/input-methods/typing_setup.py"
    if root and native.is_file():
        subprocess.run([sys.executable, str(native), "add", "unikey"], check=True)

def install_menu():
    original = MENU.read_text() if MENU.exists() else "{}\n"
    # Omarchy JSONC supports whole-line comments and trailing commas.
    plain = re.sub(r"(?m)^\s*//[^\n]*$", "", original)
    plain = re.sub(r",(\s*[}\]])", r"\1", plain)
    try:
        data = json.loads(plain)
    except json.JSONDecodeError as exc:
        raise RuntimeError("Cannot safely merge Omarchy menu extension") from exc
    if not isinstance(data, dict):
        raise RuntimeError("Expected an Omarchy menu object")
    if data.get(ID) == ENTRY:
        return
    if ID in data:
        raise RuntimeError("Vietnamese menu entry already exists; not overwriting")
    close = original.rfind("}")
    if close < 0 or original[close + 1:].strip():
        raise RuntimeError("Unexpected Omarchy menu format")
    prefix = original[:close]
    if data and not prefix.rstrip().endswith(","):
        prefix = prefix.rstrip() + ",\n"
    elif not data and prefix.strip() == "{":
        prefix += "\n"
    updated = prefix + "  " + json.dumps(ID) + ": " + json.dumps(ENTRY, ensure_ascii=False) + "\n" + original[close:]
    atomic(MENU, updated)
    print("Added Setup > Keyboard > Vietnamese Typing Method")

def install_hyprland():
    """Install a user-owned, reloadable Hyprland binding without replacing input.lua."""
    input_lua = CONFIG / "hypr/input.lua"
    bindings_lua = CONFIG / "hypr/bindings.lua"
    start = "-- omarchy-vietnamese: begin"
    end = "-- omarchy-vietnamese: end"
    # Omarchy loads hypr/input.lua and hypr/bindings.lua as separate user modules.
    # Keep all the existing compositor input options; never assign kb_layout=vi
    # (Vietnamese Telex/VNI are IMEs, not XKB keyboard layouts).
    note = ("\n" + start + "\n"
            "-- Vietnamese input uses Fcitx5 Unikey; keep the XKB layout as-is.\n"
            "-- Ctrl+Alt binding is configured in hypr/bindings.lua.\n"
            + end + "\n")
    old_input = input_lua.read_text() if input_lua.exists() else ""
    if start not in old_input:
        atomic(input_lua, old_input.rstrip() + note)
    # A chord with two modifiers must bind to a modifier keysym.
    # Bind left/right Alt while Control is held; the existing native
    # omarchy-input-method script handles cycling and status indicator.
    bind_block = ("\n" + start + "\n"
                  'o.bind("CTRL + ALT_L", "Switch Vietnamese / English", '
                  '"omarchy-input-method cycle")\n'
                  'o.bind("CTRL + ALT_R", "Switch Vietnamese / English", '
                  '"omarchy-input-method cycle")\n'
                  + end + "\n")
    original = bindings_lua.read_text() if bindings_lua.exists() else ""
    if start not in original:
        atomic(bindings_lua, original.rstrip() + bind_block)
    errors_before = subprocess.run(["hyprctl", "configerrors"], check=True,
                                   capture_output=True, text=True).stdout
    reload = subprocess.run(["hyprctl", "reload"], capture_output=True, text=True)
    if reload.returncode:
        raise RuntimeError(reload.stderr.strip() or "Hyprland reload failed")
    errors_after = subprocess.run(["hyprctl", "configerrors"], check=True,
                                  capture_output=True, text=True).stdout
    if errors_after and errors_after != errors_before:
        raise RuntimeError("Hyprland reports configuration errors: " + errors_after)
    print("Ctrl+Alt bindings added to ~/.config/hypr/bindings.lua; input.lua preserved")

def main():
    if len(sys.argv) == 2 and sys.argv[1] == "choose":
        choose()
    elif len(sys.argv) == 3 and sys.argv[1] == "apply":
        apply(sys.argv[2])
    elif len(sys.argv) == 2 and sys.argv[1] == "install-menu":
        install_menu()
    elif len(sys.argv) == 2 and sys.argv[1] == "install-keys":
        install_keys()
    elif len(sys.argv) == 2 and sys.argv[1] == "install-hyprland":
        install_hyprland()
    else:
        raise ValueError("Usage: omarchy-vietnamese choose|apply Telex|apply VNI|install-menu|install-keys|install-hyprland")

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        print("Vietnamese setup failed: " + str(exc), file=sys.stderr)
        if sys.argv[1:2] == ["choose"]:
            subprocess.run(["omarchy-notification-send", "Vietnamese input", str(exc)], check=False)
        sys.exit(1)
