import QtQuick
import Quickshell
import Quickshell.Io

Item {
    id: root
    property string omarchyPath
    property var shell
    property var manifest
    property var pluginRegistry
    property var barWidgetRegistry

    // Native removal unloads the service before deleting its directory.
    // A detached one-shot check reloads bindings only after actual removal.
    Component.onDestruction: Quickshell.execDetached(["bash", "-c",
        "sleep 2; if ! test -f ~/.config/omarchy/plugins/community.vietnamese-keyboard/manifest.json; then hyprctl reload; fi"])

    // Check only on enable/load; no privileged actions until the user
    // selects a typing method and approves package installation.
    Timer {
        interval: 1500
        running: true
        repeat: false
        onTriggered: setup.running = true
    }
    Process {
        id: setup
        command: ["bash", "-c", "state=\"\${XDG_STATE_HOME:-$HOME/.local/state}/omarchy-vietnamese\"; test -f \"$state/configured\" && exit 0; exec bash \"$1\"", "vietnamese-setup", Qt.resolvedUrl("first-run.sh").toString().replace(/^file:\/\//, "")]
    }
}
