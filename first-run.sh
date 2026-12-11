#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "$0")" && pwd)"
state="${XDG_STATE_HOME:-$HOME/.local/state}/omarchy-vietnamese"
mkdir -p "$state"
exec 9>"$state/setup.lock"
flock -n 9 || exit 0
[[ ! -f "$state/configured" ]] || exit 0
choice="$(omarchy-menu-select "Set up Vietnamese keyboard" "Set up now" "Later")" || exit 0
[[ "$choice" == "Set up now" ]] || exit 0
# Run in a terminal so package manager authentication and errors are visible.
omarchy-launch-floating-terminal-with-presentation bash "$root/install.sh"
