import QtQuick
import QtQuick.Controls
import QtQuick.Shapes

Item {
    id: root
    property var colors: ({
        background: "#121917", tile: "#161d1a", border: "#25332d",
        text: "#cfe8dc", muted: "#7faf9d", accent: "#04e38a",
        track: Qt.rgba(0.81, 0.91, 0.86, 0.20),
        loadLow: "#39e69d", loadMedium: "#ffc05a", loadHigh: "#ff6469"
    })

    GridView {
        id: grid
        objectName: "cpuGrid"
        anchors.fill: parent
        clip: true
        model: cpuModel
        property int columns: Math.max(1, Math.min(Math.ceil(Math.max(1, count) / 2),
                                                   Math.floor(width / cpuModel.minimumCellWidth)))
        cellWidth: Math.max(1, Math.floor(width / columns))
        cellHeight: Math.max(70, Math.min(90, Math.floor(height / 2)))
        boundsBehavior: Flickable.StopAtBounds
        interactive: contentHeight > height
        ScrollBar.vertical: ScrollBar { policy: ScrollBar.AsNeeded }

        delegate: Item {
            id: tile
            required property string cpuLabel
            required property int usage
            required property var threadUsages
            required property string tooltipText
            width: grid.cellWidth
            height: grid.cellHeight

            Rectangle {
                id: card
                anchors.fill: parent
                anchors.margins: 2
                radius: 8
                color: root.colors.tile
                border.width: 1
                border.color: hover.hovered ? root.colors.accent :
                              tile.usage >= 85 ? root.colors.loadHigh : root.colors.border

                Text {
                    id: label
                    anchors.top: parent.top
                    anchors.topMargin: 3
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: tile.cpuLabel
                    font.pixelSize: 10
                    font.weight: Font.DemiBold
                    color: root.colors.text
                }

                Text {
                    id: value
                    anchors.bottom: parent.bottom
                    anchors.bottomMargin: 3
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: tile.usage < 0 ? "—" : tile.usage + "%"
                    color: root.colors.text
                    font.pixelSize: 12
                    font.bold: true
                }

                Row {
                    id: meters
                    anchors.top: label.bottom
                    anchors.topMargin: 3
                    anchors.bottom: value.top
                    anchors.bottomMargin: 3
                    anchors.horizontalCenter: parent.horizontalCenter
                    width: Math.min(Math.max(1, card.width - 10),
                                    Math.max(1, tile.threadUsages.length) * 32)
                    spacing: 2
                    Repeater {
                        model: tile.threadUsages.length
                        delegate: Item {
                            id: meter
                            required property int index
                            property real load: tile.threadUsages[index] === undefined ? -1 : tile.threadUsages[index]
                            width: Math.max(1, (meters.width - meters.spacing *
                                               (tile.threadUsages.length - 1)) /
                                               Math.max(1, tile.threadUsages.length))
                            height: meters.height
                            readonly property real pitch: height / 10
                            readonly property int full: Math.floor(Math.max(0, load) / 10)
                            readonly property real fraction: Math.max(0, load) / 10 - full
                            readonly property color partialColor: full < 5 ? root.colors.loadLow :
                                                                  full < 8 ? root.colors.loadMedium : root.colors.loadHigh

                            function chevron(i) {
                                const y = height - (i + 1) * pitch
                                const x = width / 2
                                const tip = pitch * 0.08
                                const side = pitch * 0.48
                                const thickness = pitch * 0.32
                                return "M 0 " + (y + side) + " L " + x + " " + (y + tip) +
                                    " L " + width + " " + (y + side) +
                                    " L " + width + " " + (y + side + thickness) +
                                    " L " + x + " " + (y + tip + thickness) +
                                    " L 0 " + (y + side + thickness) + " Z "
                            }

                            function band(first, last) {
                                let result = ""
                                for (let i = first; i < Math.min(10, last); ++i)
                                    result += chevron(i)
                                return result
                            }

                            Shape {
                                anchors.fill: parent
                                visible: meter.load >= 0
                                ShapePath {
                                    strokeWidth: -1
                                    fillColor: root.colors.track
                                    PathSvg { path: meter.band(0, 10) }
                                }
                                ShapePath {
                                    strokeWidth: -1
                                    fillColor: root.colors.loadLow
                                    PathSvg { path: meter.band(0, Math.min(5, meter.full)) }
                                }
                                ShapePath {
                                    strokeWidth: -1
                                    fillColor: root.colors.loadMedium
                                    PathSvg { path: meter.band(5, Math.min(8, meter.full)) }
                                }
                                ShapePath {
                                    strokeWidth: -1
                                    fillColor: root.colors.loadHigh
                                    PathSvg { path: meter.band(8, meter.full) }
                                }
                                ShapePath {
                                    strokeWidth: -1
                                    fillColor: Qt.rgba(meter.partialColor.r, meter.partialColor.g,
                                                       meter.partialColor.b, meter.fraction)
                                    PathSvg {
                                        path: meter.full < 10 && meter.fraction > 0 ?
                                              meter.chevron(meter.full) : ""
                                    }
                                }
                            }
                            Text {
                                anchors.centerIn: parent
                                visible: meter.load < 0
                                text: "—"
                                color: root.colors.muted
                                font.pixelSize: 10
                            }
                        }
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
