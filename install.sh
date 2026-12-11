#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "$0")" && pwd)"
state="${XDG_STATE_HOME:-$HOME/.local/state}/omarchy-vietnamese"
mkdir -p "$state"
exec 8>"$state/install.lock"
flock -n 8 || { echo "Setup already running"; exit 1; }

if [[ -z "${OMARCHY_PATH:-}" || ! -f "${OMARCHY_PATH:-}/default/input-methods/typing_setup.py" ]]; then
  echo "Requires Omarchy 4 native Input Methods support." >&2
  exit 1
fi
for command in omarchy-menu-select omarchy-pkg-add omarchy-restart-xcompose python3; do
  command -v "$command" >/dev/null || { echo "Missing command: $command" >&2; exit 1; }
done

if ! choice="$(omarchy-menu-select "Vietnamese typing method" "Telex" "VNI")"; then
  echo "Cancelled; no changes made."
  exit 0
fi
case "$choice" in Telex|VNI) ;; *) echo "Unexpected selection: $choice" >&2; exit 1 ;; esac

# The native picker only lists presets and currently selected engines.
# Register a persistent catalog entry, without replacing the picker.
preset="$OMARCHY_PATH/default/input-methods/presets.json"
if [[ -w "$preset" ]]; then
  python3 "$ROOT/scripts/register-preset.py" "$preset"
else
  sudo python3 "$ROOT/scripts/register-preset.py" "$preset"
fi
if ! pacman -Q fcitx5-unikey >/dev/null 2>&1; then
  omarchy-pkg-add fcitx5-unikey
fi
systemctl --user is-active --quiet omarchy-fcitx5.service || systemctl --user start omarchy-fcitx5.service
# Native add loads a missing engine and restarts only if necessary.
python3 "$OMARCHY_PATH/default/input-methods/typing_setup.py" add unikey

mkdir -p "$HOME/.local/bin"
install -m 755 "$ROOT/scripts/omarchy-vietnamese.py" "$HOME/.local/bin/omarchy-vietnamese"
setup_args=(setup "$choice")
plugin_dir="${XDG_CONFIG_HOME:-$HOME/.config}/omarchy/plugins/community.vietnamese-keyboard"
if [[ "$ROOT/manifest.json" -ef "$plugin_dir/manifest.json" ]]; then
  setup_args+=(--plugin)
fi
python3 "$HOME/.local/bin/omarchy-vietnamese" "${setup_args[@]}"

touch "$state/configured"

echo "Installed Vietnamese ($choice) into Omarchy's native Input Methods."
echo "Ctrl+Alt toggles input through Hyprland; Super+Space remains the launcher."
echo "Change typing style: Setup > Keyboard > Vietnamese Typing Method."
