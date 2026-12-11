#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd -- "$(dirname -- "$0")" && pwd)"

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

omarchy-pkg-add fcitx5-unikey
omarchy-restart-xcompose
# Native Omarchy API used by Setup > Keyboard > Input Methods
python3 "$OMARCHY_PATH/default/input-methods/typing_setup.py" add unikey

mkdir -p "$HOME/.local/bin"
install -m 755 "$ROOT/scripts/omarchy-vietnamese.py" "$HOME/.local/bin/omarchy-vietnamese"
python3 "$HOME/.local/bin/omarchy-vietnamese" apply "$choice"
python3 "$HOME/.local/bin/omarchy-vietnamese" install-hyprland
python3 "$HOME/.local/bin/omarchy-vietnamese" install-menu

state="${XDG_STATE_HOME:-$HOME/.local/state}/omarchy-vietnamese"
mkdir -p "$state"
touch "$state/configured"

echo "Installed Vietnamese ($choice) into Omarchy's native Input Methods."
echo "Ctrl+Alt toggles input through Hyprland; Super+Space remains the launcher."
echo "Change typing style: Setup > Keyboard > Vietnamese Typing Method."
