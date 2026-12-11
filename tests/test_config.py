#!/usr/bin/env python3
"""Offline tests for native menu and Fcitx5 config editing."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("omarchy_vietnamese", ROOT / "scripts/omarchy-vietnamese.py")
app = importlib.util.module_from_spec(spec)
spec.loader.exec_module(app)

class ConfigTests(unittest.TestCase):
    def test_live_typing_mode(self):
        with patch.object(app.subprocess, "run") as run:
            app.apply("VNI")
            args = run.call_args.args[0]
            self.assertIn("--auto-start=no", args)
            self.assertEqual(args[-3:], ["InputMethod", "s", "VNI"])

    def test_native_preset_idempotent(self):
        spec = importlib.util.spec_from_file_location("preset", ROOT / "scripts/register-preset.py")
        preset = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(preset)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "presets.json"
            path.write_text('{"mozc":{"label":"Japanese"}}')
            self.assertTrue(preset.register(path))
            once = path.read_text()
            self.assertEqual(json.loads(once)["unikey"]["label"], "Vietnamese (Unikey)")
            self.assertEqual(json.loads(once)["mozc"]["label"], "Japanese")
            self.assertFalse(preset.register(path))
            self.assertEqual(path.read_text(), once)

    def test_telex_vni_setting_preserves_other_options(self):
        original = "SpellCheck=True\nInputMethod=0\nMacro=False\n"
        self.assertEqual(app.set_option(original, "InputMethod", "1"), "SpellCheck=True\nInputMethod=1\nMacro=False\n")
        self.assertEqual(app.set_option("", "InputMethod", "0"), "InputMethod=0\n")

    def test_hotkey_section_preserves_other_sections(self):
        original = "[Behavior]\nActiveByDefault=False\n\n[Hotkey/TriggerKeys]\n0=Zenkaku_Hankaku\n\n[Hotkey/AltTriggerKeys]\n0=Shift_L\n"
        changed = app.set_hotkeys(original)
        self.assertIn("0=Control+Alt_L", changed)
        self.assertIn("1=Alt+Control_L", changed)
        self.assertIn("[Behavior]\nActiveByDefault=False", changed)
        self.assertIn("[Hotkey/AltTriggerKeys]\n0=Shift_L", changed)
        self.assertEqual(app.set_hotkeys(changed), changed)

    def test_menu_extension_preserves_existing_keys_and_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            app.MENU = Path(tmp) / "omarchy-menu.jsonc"
            app.MENU.write_text('{\n  // custom menu\n  "setup.my-custom": {"label": "Custom"},\n}\n')
            app.install_menu()
            once = app.MENU.read_text()
            parsed = json.loads(once.replace("  // custom menu", "").replace(",\n}", "\n}"))
            self.assertIn("setup.my-custom", parsed)
            self.assertEqual(parsed[app.ID], app.ENTRY)
            app.install_menu()
            self.assertEqual(app.MENU.read_text(), once)

if __name__ == "__main__":
    unittest.main()
