# Omarchy Vietnamese Keyboard Integration

Native Vietnamese input for **Omarchy 4 (Quattro)**. The installer uses Omarchy's built-in Fcitx5 setup, **Input Methods** menu and keyboard status indicator, rather than installing a separate bar or input framework.

## Install

```bash
git clone https://github.com/duong030907-debug/omarchy-vietnames-keyboard-plugin.git
cd omarchy-vietnames-keyboard-plugin
bash install.sh
```

The Omarchy picker asks you to choose **Telex** or **VNI** before making changes. The installer then installs the Arch Linux package `fcitx5-unikey`, restarts Omarchy's Fcitx5 service, adds Unikey to Omarchy's existing input-method group and configures your typing method.

## Native Omarchy controls

- **Setup > Keyboard > Input Methods:** Enable, disable or reorder Unikey using Omarchy's native input-method picker, alongside the other input methods.
- **Setup > Keyboard > Vietnamese Typing Method:** Choose Telex or VNI through a native Omarchy picker. This is added through the supported user menu extension.
- **Ctrl + Alt:** Configured as the Fcitx5 trigger for switching between English and Vietnamese (modifier-only combination, either order). This may conflict with other Ctrl+Alt shortcuts, and requires testing on your keyboard.
- **Super + Space:** Remains the Omarchy launcher.
- **Super + I:** Omarchy's built-in input-method cycling continues to work.

Alternatively, change the typing style from your terminal:

```bash
omarchy-vietnamese choose
omarchy-vietnamese apply Telex
omarchy-vietnamese apply VNI
```

### Why not `omarchy plugin add`?

This repository is an **input-method integration package**, not a Quickshell display widget. Omarchy's plugin manager does not execute install hooks or request package-manager privileges. Run `bash install.sh` once to set up the Vietnamese engine. The result is managed through Omarchy's *native* input-method settings.

The installer does not modify Omarchy's shipped `presets.json` or source files and does not replace your keyboard layout. It adds Unikey to the live Fcitx5 input group and one entry to the user's Omarchy menu extension (`~/.config/omarchy/extensions/omarchy-menu.jsonc`).

## Troubleshooting

Use `fcitx5-remote -l` to list input methods, `fcitx5-remote -n` to show the active engine, and `omarchy-restart-xcompose` to restart the input service if Unikey does not appear.

To restore a previous toggle shortcut, edit `[Hotkey/TriggerKeys]` in `~/.config/fcitx5/config` or use Fcitx5's configuration tool. Modifier-only shortcuts can consume key combinations used by other applications.

**Verification:** The setup paths and integration APIs match the Omarchy Quattro source. End-to-end installation, typing and Ctrl+Alt behavior still need testing on a running Omarchy 4 desktop.
