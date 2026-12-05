import QtQuick
import QtQuick.Controls

Item {
    id: root
    property var colors: ({
        background: "#121917", tile: "#161d1a", border: "#25332d",
        text: "#cfe8dc", muted: "#7faf9d", accent: "#04e38a"
    })

    GridView {
        id: grid
        objectName: "cpuGrid"
        anchors.fill: parent
        clip: true
        model: cpuModel
        property int columns: Math.max(1, Math.min(Math.ceil(Math.max(1, count) / 2),
                                                   Math.floor(width / 58)))
        cellWidth: Math.max(1, Math.floor(width / columns))
        cellHeight: Math.max(70, Math.min(90, Math.floor(height / 2)))
        boundsBehavior: Flickable.StopAtBounds
        interactive: contentHeight > height
        ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }

        delegate: Item {
            id: tile
            required property string cpuLabel
            required property string coreLabel
            required property int usage
            required property string tooltipText
            width: grid.cellWidth
            height: grid.cellHeight

            Rectangle {
                anchors.fill: parent
                anchors.margins: 2
                radius: 7
                color: root.colors.tile
                border.width: 1
                border.color: hover.hovered ? root.colors.accent : root.colors.border

                Text {
                    anchors.top: parent.top
                    anchors.topMargin: 4
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: tile.cpuLabel
                    font.pixelSize: 10
                    color: root.colors.text
                }
                Text {
                    anchors.top: parent.top
                    anchors.topMargin: 18
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: tile.coreLabel
                    font.pixelSize: 10
                    color: root.colors.muted
                }
                Text {
                    anchors.centerIn: parent
                    anchors.verticalCenterOffset: 6
                    text: tile.usage < 0 ? "—" : tile.usage + "%"
                    color: root.colors.text
                    font.pixelSize: 15
                    font.bold: true
                }
                Rectangle {
                    anchors.left: parent.left
                    anchors.right: parent.right
                    anchors.bottom: parent.bottom
                    anchors.margins: 6
                    height: 5
                    radius: 2.5
                    color: root.colors.border
                    Rectangle {
                        width: parent.width * Math.max(0, tile.usage) / 100
                        height: parent.height
                        radius: 2.5
                        color: tile.usage >= 85 ? "#ef5350" :
                               tile.usage >= 50 ? "#ffa726" : root.colors.accent
                        Behavior on width { NumberAnimation { duration: 180 } }
                    }
                }
                HoverHandler { id: hover }
                ToolTip.visible: hover.hovered
                ToolTip.delay: 450
                ToolTip.text: tile.tooltipText
            }
        }
    }
}
