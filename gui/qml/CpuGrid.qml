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
            readonly property color loadColor: usage >= 85 ? root.colors.loadHigh :
                                                 usage >= 50 ? root.colors.loadMedium :
                                                 root.colors.loadLow
            property real displayedUsage: Math.max(0, usage)
            Behavior on displayedUsage {
                NumberAnimation { duration: 240; easing.type: Easing.OutCubic }
            }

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
                    anchors.top: parent.top
                    anchors.topMargin: 3
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: tile.cpuLabel
                    font.pixelSize: 10
                    font.weight: Font.DemiBold
                    color: root.colors.text
                }

                Item {
                    id: dial
                    anchors.centerIn: parent
                    width: Math.max(1, Math.min(parent.width - 8, parent.height - 30, 60))
                    height: width
                    readonly property real arcRadius: Math.max(1, width / 2 - 4)

                    Shape {
                        anchors.fill: parent
                        ShapePath {
                            strokeColor: root.colors.track
                            strokeWidth: 3.5
                            capStyle: ShapePath.RoundCap
                            fillColor: "transparent"
                            PathAngleArc {
                                centerX: dial.width / 2
                                centerY: dial.height / 2
                                radiusX: dial.arcRadius
                                radiusY: dial.arcRadius
                                startAngle: 135
                                sweepAngle: 270
                            }
                        }
                    }

                    // A restrained halo, only while the CPU is heavily loaded.
                    // Ordinary updates use geometry, not full-frame blur effects.
                    Shape {
                        anchors.fill: parent
                        visible: tile.usage >= 85
                        opacity: 0.22
                        ShapePath {
                            strokeColor: tile.loadColor
                            strokeWidth: 7
                            capStyle: ShapePath.RoundCap
                            fillColor: "transparent"
                            PathAngleArc {
                                centerX: dial.width / 2
                                centerY: dial.height / 2
                                radiusX: dial.arcRadius
                                radiusY: dial.arcRadius
                                startAngle: 135
                                sweepAngle: 270 * tile.displayedUsage / 100
                            }
                        }
                    }

                    Shape {
                        anchors.fill: parent
                        visible: tile.usage >= 0 && tile.displayedUsage > 0
                        ShapePath {
                            strokeColor: tile.loadColor
                            strokeWidth: 4
                            capStyle: ShapePath.RoundCap
                            fillColor: "transparent"
                            PathAngleArc {
                                centerX: dial.width / 2
                                centerY: dial.height / 2
                                radiusX: dial.arcRadius
                                radiusY: dial.arcRadius
                                startAngle: 135
                                sweepAngle: 270 * tile.displayedUsage / 100
                            }
                        }
                    }

                    Text {
                        anchors.centerIn: parent
                        width: Math.max(1, parent.width - 12)
                        height: Math.max(1, parent.height - 12)
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                        text: tile.usage < 0 ? "—" : tile.usage + "%"
                        color: root.colors.text
                        font.pixelSize: Math.min(17, Math.max(11, Math.round(dial.width * 0.31)))
                        fontSizeMode: Text.Fit
                        minimumPixelSize: 8
                        font.bold: true
                    }
                }

                Text {
                    anchors.bottom: parent.bottom
                    anchors.bottomMargin: 3
                    anchors.horizontalCenter: parent.horizontalCenter
                    text: tile.coreLabel
                    font.pixelSize: 10
                    color: root.colors.muted
                }

                HoverHandler { id: hover }
                ToolTip.visible: hover.hovered
                ToolTip.delay: 450
                ToolTip.text: tile.tooltipText
            }
        }
    }
}
