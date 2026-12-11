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

    def test_menu_extension_inserts_comma_before_trailing_comment(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "omarchy-menu.jsonc"
            comment = "  // custom menu ends here }"
            path.write_text('{\n  "setup.my-custom": {}\n' + comment + '\n}\n')
            with patch.object(app, "MENU", path):
                app.install_menu()
                once = path.read_text()
                self.assertIn('  "setup.my-custom": {},\n' + comment + "\n", once)
                parsed = json.loads(once.replace(comment, ""))
                self.assertEqual(parsed, {"setup.my-custom": {}, app.ID: app.ENTRY})
                app.install_menu()
                self.assertEqual(path.read_text(), once)

    def test_binding_guard_only_applies_to_plugin_install(self):
        with tempfile.TemporaryDirectory() as tmp:
            config = Path(tmp)
            path = config / "hypr/bindings.lua"
            with patch.object(app, "CONFIG", config), patch.object(app.subprocess, "run") as run:
                run.return_value.stdout = ""
                app.install_hyprland(plugin_install=True)
                self.assertIn(str(config / "omarchy/plugins/community.vietnamese-keyboard/manifest.json"), path.read_text())
                self.assertEqual(path.read_text().count("&& omarchy-input-method cycle"), 4)
                app.install_hyprland()
                manual = path.read_text()
                self.assertEqual(manual.count('"omarchy-input-method cycle"'), 4)
                self.assertEqual(manual.count("-- omarchy-vietnamese: begin"), 1)
                self.assertNotIn("manifest.json", manual)

if __name__ == "__main__":
    unittest.main()
