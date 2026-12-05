import QtQuick
import QtQuick.Controls

Item {
    id: root
    property var colors: ({
        background: "#121917", tile: "#161d1a", border: "#25332d",
        text: "#cfe8dc", muted: "#7faf9d", accent: "#04e38a",
        track: Qt.rgba(0.81, 0.91, 0.86, 0.165),
        loadLow: "#39e69d", loadMedium: "#ffc05a", loadHigh: "#ff6469"
    })

    GridView {
        id: grid
        objectName: "cpuGrid"
        anchors.fill: parent
        clip: true
        model: cpuModel
        // The context model may become null during construction or teardown.
        // Keep the layout valid until the model is available again.
        property int columns: cpuModel ? Math.max(1, Math.min(
                                  Math.ceil(Math.max(1, count) / 2),
                                  Math.floor(width / Math.max(1, cpuModel.minimumCellWidth)))) : 1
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

                Canvas {
                    id: meters
                    anchors.top: label.bottom
                    anchors.topMargin: 1
                    anchors.bottom: value.top
                    anchors.bottomMargin: 1
                    anchors.horizontalCenter: parent.horizontalCenter
                    width: Math.min(Math.max(1, card.width - 10),
                                    Math.max(1, readings.length) * 24)
                    property var readings: tile.threadUsages
                    property var paletteColors: root.colors
                    antialiasing: true
                    smooth: true
                    renderTarget: Canvas.Image
                    onReadingsChanged: requestPaint()
                    onPaletteColorsChanged: requestPaint()
                    onWidthChanged: requestPaint()
                    onHeightChanged: requestPaint()
                    onAvailableChanged: if (available) requestPaint()

                    onPaint: {
                        const ctx = getContext("2d")
                        ctx.clearRect(0, 0, width, height)
                        const count = readings.length
                        if (!count || width < 1 || height < 1)
                            return
                        const gap = 4
                        const column = Math.max(1, (width - gap * (count - 1)) / count)
                        const segments = 8
                        const pitch = height / segments
                        const line = Math.min(1.35, pitch * 0.30)
                        const rise = pitch * 0.55
                        const pad = line / 2 + 0.5
                        ctx.lineWidth = line
                        ctx.lineJoin = "round"
                        ctx.lineCap = "round"
                        for (let n = 0; n < count; ++n) {
                            const x = n * (column + gap)
                            const load = readings[n]
                            if (load < 0) {
                                ctx.globalAlpha = 1
                                ctx.fillStyle = paletteColors.muted
                                ctx.font = "10px sans-serif"
                                ctx.textAlign = "center"
                                ctx.textBaseline = "middle"
                                ctx.fillText("—", x + column / 2, height / 2)
                                continue
                            }
                            for (let j = 0; j < segments; ++j) {
                                const y = height - (j + 0.5) * pitch
                                const inset = Math.min(pad, column / 3)
                                ctx.beginPath()
                                ctx.moveTo(x + inset, y + rise / 2)
                                ctx.lineTo(x + column / 2, y - rise / 2)
                                ctx.lineTo(x + column - inset, y + rise / 2)
                                ctx.globalAlpha = 1
                                ctx.strokeStyle = paletteColors.track
                                ctx.stroke()
                                const fraction = Math.max(0, Math.min(1, load * segments / 100 - j))
                                if (fraction > 0) {
                                    ctx.globalAlpha = fraction
                                    ctx.strokeStyle = j < 4 ? paletteColors.loadLow :
                                                      j < 6 ? paletteColors.loadMedium :
                                                              paletteColors.loadHigh
                                    ctx.stroke()
                                }
                            }
                        }
                        ctx.globalAlpha = 1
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
