# Omarchy Vietnamese Keyboard Integration

Native Vietnamese input for **Omarchy 4 (Quattro)**. The installer uses Omarchy's built-in Fcitx5 setup, **Input Methods** menu and keyboard status indicator, rather than installing a separate bar or input framework.

## Install through Omarchy

Open **Setup > Plugins > Add**, paste the repository URL below, then enable **Vietnamese Keyboard** under Setup > Plugins > Enable.

```bash
omarchy plugin add https://github.com/duong030907-debug/omarchy-vietnames-keyboard-plugin.git
omarchy plugin enable community.vietnamese-keyboard
```

On enable, the plugin offers first-run setup. Choose Set up now, then Telex or VNI. Package installation runs in a visible terminal. If cancelled, disable and re-enable the plugin to retry. Successful setup is remembered across shell restarts.

## Manual installation (alternative)

```bash
git clone https://github.com/duong030907-debug/omarchy-vietnames-keyboard-plugin.git
cd omarchy-vietnames-keyboard-plugin
bash install.sh
```

The Omarchy picker asks you to choose **Telex** or **VNI** before making changes. The installer then installs the Arch Linux package `fcitx5-unikey`, lets Omarchy restart Fcitx5 only if the engine is missing, adds Unikey to Omarchy's existing input-method group and configures your typing method.

## Native Omarchy controls

- **Setup > Keyboard > Input Methods:** Enable, disable or reorder Unikey using Omarchy's native input-method picker, alongside the other input methods.
- **Setup > Keyboard > Vietnamese Typing Method:** Choose Telex or VNI through a native Omarchy picker. This is added through the supported user menu extension.
- **Ctrl + Alt:** Configured in the user's `~/.config/hypr/bindings.lua` to invoke Omarchy's own `omarchy-input-method cycle` command; the plugin also marks its integration in `~/.config/hypr/input.lua` without changing keyboard layouts. Modifier-only bindings require testing on the user's Hyprland version.
- **Super + Space:** Remains the Omarchy launcher.
- **Super + I:** Omarchy's built-in input-method cycling continues to work.

Alternatively, change the typing style from your terminal:

```bash
omarchy-vietnamese choose
omarchy-vietnamese apply Telex
omarchy-vietnamese apply VNI
```

### Plugin lifecycle

The native plugin is a headless service, not an extra bar widget. Adding it clones the repository; enabling it launches the first-run prompt. Disabling or removing the plugin does not uninstall the input engine or undo user keyboard settings.

The installer adds one entry to Omarchy's shipped `default/input-methods/presets.json` (sudo if needed), because the native picker has no user preset extension. An Omarchy update may overwrite it; rerun install.sh to restore it. No executable Omarchy source is patched, and your keyboard layout is preserved. It adds Unikey to the live Fcitx5 input group and one entry to the user's Omarchy menu extension (`~/.config/omarchy/extensions/omarchy-menu.jsonc`).

## Updating existing installations

```bash
omarchy plugin update community.vietnamese-keyboard
bash ~/.config/omarchy/plugins/community.vietnamese-keyboard/install.sh
```

## Troubleshooting

Use `fcitx5-remote -l` to list input methods, `fcitx5-remote -n` to show the active engine, and `omarchy-restart-xcompose` to restart the input service if Unikey does not appear.

To remove the Ctrl+Alt shortcut, delete the block between `-- omarchy-vietnamese: begin` and `-- omarchy-vietnamese: end` in `~/.config/hypr/bindings.lua`, then run `hyprctl reload`. Modifier-only shortcuts can conflict with applications and may not work with every Hyprland version.

**Verification:** The setup paths and integration APIs match the Omarchy Quattro source. End-to-end installation, typing and Ctrl+Alt behavior still need testing on a running Omarchy 4 desktop.
