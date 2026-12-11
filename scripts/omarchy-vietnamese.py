#!/usr/bin/env python3
"""Native Fcitx5 Unikey config and Omarchy menu extension."""
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import tempfile

HOME = Path.home()
CONFIG = Path(os.getenv("XDG_CONFIG_HOME") or HOME / ".config")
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

def apply(mode):
    if mode not in ("Telex", "VNI"):
        raise ValueError("Typing method must be Telex or VNI")
    # Use the live addon API; enum values are names, not numeric indexes.
    subprocess.run(["busctl", "--user", "--auto-start=no", "call",
                    "org.fcitx.Fcitx5", "/controller",
                    "org.fcitx.Fcitx.Controller1", "SetConfig", "sv",
                    "fcitx://config/addon/unikey", "a{sv}", "1",
                    "InputMethod", "s", mode], check=True)
    print("Vietnamese typing style: " + mode)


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

def install_menu():
    original = MENU.read_text() if MENU.exists() else "{}\n"
    # Omarchy JSONC supports whole-line comments and trailing commas.
    uncommented = re.sub(r"(?m)^[ \t]*//[^\n]*$", lambda match: " " * len(match[0]), original)
    plain = re.sub(r",(\s*[}\]])", r"\1", uncommented)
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
    close = uncommented.rfind("}")
    prefix = original[:close]
    tokens = uncommented[:close].rstrip()
    if data and not tokens.endswith(","):
        insert = len(tokens)
        prefix = prefix[:insert] + "," + prefix[insert:]
    if not prefix.endswith("\n"):
        prefix += "\n"
    updated = prefix + "  " + json.dumps(ID) + ": " + json.dumps(ENTRY, ensure_ascii=False) + "\n" + original[close:]
    atomic(MENU, updated)
    print("Added Setup > Keyboard > Vietnamese Typing Method")

def install_hyprland(plugin_install=False):
    """Install a user-owned, reloadable Hyprland binding without replacing input.lua."""
    path = CONFIG / "hypr/bindings.lua"
    original = path.read_text() if path.exists() else ""
    start = "-- omarchy-vietnamese: begin"
    end = "-- omarchy-vietnamese: end"
    command = "omarchy-input-method cycle"
    manifest = CONFIG / "omarchy/plugins/community.vietnamese-keyboard/manifest.json"
    if plugin_install:
        command = f"test -f {shlex.quote(str(manifest))} && {command}"
    bindings = [
        f'o.bind("{mods}", "Switch input language", {json.dumps(command, ensure_ascii=False)}, {{release = true}})'
        for mods in ("CTRL + ALT_L", "CTRL + ALT_R", "ALT + CONTROL_L", "ALT + CONTROL_R")
    ]
    if plugin_install:
        bindings = [
            f"local vn_plugin = io.open({json.dumps(str(manifest), ensure_ascii=False)}, \"r\")",
            "if vn_plugin then",
            "  vn_plugin:close()",
            *("  " + binding for binding in bindings),
            "end",
        ]
    block = "\n".join([start, *bindings, end])
    if start in original:
        if end not in original:
            raise RuntimeError("Incomplete Vietnamese binding block")
        updated = re.sub(re.escape(start) + r".*?" + re.escape(end),
                         lambda _: block, original, count=1, flags=re.S)
    else:
        updated = original.rstrip() + "\n\n" + block + "\n"
    if updated == original:
        return
    def errors():
        return subprocess.run(["hyprctl", "configerrors"], check=True,
                              capture_output=True, text=True).stdout.strip()
    before = errors()
    existed = path.exists()
    atomic(path, updated)
    try:
        subprocess.run(["hyprctl", "reload"], check=True)
        after = errors()
        if after and after != before:
            raise RuntimeError(after)
    except BaseException:
        if existed:
            atomic(path, original)
        else:
            path.unlink(missing_ok=True)
        subprocess.run(["hyprctl", "reload"], check=False)
        raise

def main():
    if len(sys.argv) == 2 and sys.argv[1] == "choose":
        choose()
    elif len(sys.argv) == 3 and sys.argv[1] == "apply":
        apply(sys.argv[2])
    elif sys.argv[1:2] == ["setup"] and len(sys.argv) >= 3 and sys.argv[3:] in ([], ["--plugin"]):
        apply(sys.argv[2])
        install_menu()
        install_hyprland(plugin_install=len(sys.argv) == 4)
    elif len(sys.argv) == 2 and sys.argv[1] == "install-menu":
        install_menu()
    elif len(sys.argv) == 2 and sys.argv[1] == "install-hyprland":
        install_hyprland()
    else:
        raise ValueError("Usage: omarchy-vietnamese choose|apply Telex|apply VNI|install-menu|install-hyprland")

if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, RuntimeError, subprocess.CalledProcessError) as exc:
        print("Vietnamese setup failed: " + str(exc), file=sys.stderr)
        if sys.argv[1:2] == ["choose"]:
            subprocess.run(["omarchy-notification-send", "Vietnamese input", str(exc)], check=False)
        sys.exit(1)
