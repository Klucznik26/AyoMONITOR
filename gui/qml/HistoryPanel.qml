import QtQuick

Item {
    id: root
    property var rows: []
    property var colors: ({
        text: "#cfe8dc", muted: "#7faf9d", track: "#33443b",
        cpu: "#39e69d", gpu: "#55b9ee", temperature: "#efad58", ram: "#b69cf5"
    })

    Column {
        anchors.fill: parent
        Repeater {
            model: 4
            delegate: Item {
                id: chart
                required property int index
                property var rowData: root.rows.length > index ? root.rows[index] : null
                property color accent: [root.colors.cpu, root.colors.gpu,
                                        root.colors.temperature, root.colors.ram][index]
                width: root.width
                height: Math.max(0, (root.height-16)/4)

                Text {
                    anchors.left: parent.left
                    anchors.right: latest.left
                    anchors.leftMargin: 2
                    anchors.rightMargin: 4
                    anchors.top: parent.top
                    text: chart.rowData ? chart.rowData.label : ""
                    color: root.colors.text
                    font.pixelSize: 11
                    font.weight: Font.DemiBold
                    elide: Text.ElideRight
                }
                Text {
                    id: latest
                    anchors.right: parent.right
                    anchors.rightMargin: 2
                    anchors.top: parent.top
                    text: chart.rowData ? chart.rowData.value : "—"
                    color: chart.accent
                    font.pixelSize: 12
                    font.bold: true
                }
                Canvas {
                    id: plot
                    x: 2
                    y: 20
                    width: Math.max(1, parent.width-36)
                    height: Math.max(1, parent.height-25)
                    antialiasing: true
                    smooth: true
                    renderTarget: Canvas.Image
                    property var readings: chart.rowData ? chart.rowData.points : []
                    property color strokeColor: chart.accent
                    property color gridColor: root.colors.track
                    onReadingsChanged: requestPaint()
                    onStrokeColorChanged: requestPaint()
                    onGridColorChanged: requestPaint()
                    onWidthChanged: requestPaint()
                    onHeightChanged: requestPaint()
                    onAvailableChanged: if (available) requestPaint()
                    onPaint: {
                        const ctx = getContext("2d")
                        ctx.clearRect(0, 0, width, height)
                        const left = 1, right = Math.max(1, width-1)
                        const top = 1, bottom = Math.max(1, height-1)
                        ctx.globalAlpha = 1
                        ctx.lineWidth = 1
                        ctx.strokeStyle = gridColor
                        ctx.beginPath()
                        for (let j = 0; j < 3; j++) {
                            const y = top + (bottom-top)*j/2
                            ctx.moveTo(left, y)
                            ctx.lineTo(right, y)
                        }
                        ctx.stroke()
                        let segment = []
                        function drawSegment() {
                            if (!segment.length) return
                            ctx.beginPath()
                            ctx.moveTo(segment[0].x, segment[0].y)
                            for (let i=1; i<segment.length; ++i)
                                ctx.lineTo(segment[i].x, segment[i].y)
                            ctx.lineTo(segment[segment.length-1].x, bottom)
                            ctx.lineTo(segment[0].x, bottom)
                            ctx.closePath()
                            ctx.fillStyle = strokeColor
                            ctx.globalAlpha = .12
                            ctx.fill()
                            ctx.globalAlpha = 1
                            ctx.strokeStyle = strokeColor
                            ctx.lineWidth = 1.4
                            ctx.lineCap = "round"
                            ctx.lineJoin = "round"
                            ctx.beginPath()
                            ctx.moveTo(segment[0].x, segment[0].y)
                            if (segment.length === 1)
                                ctx.lineTo(segment[0].x+.1, segment[0].y)
                            for (let i=1; i<segment.length; ++i)
                                ctx.lineTo(segment[i].x, segment[i].y)
                            ctx.stroke()
                        }
                        for (let i=0; i<readings.length; ++i) {
                            const point = readings[i]
                            if (point.y < 0) {
                                drawSegment()
                                segment = []
                            } else {
                                segment.push({x: left+point.x*(right-left),
                                              y: bottom-point.y*(bottom-top)})
                            }
                        }
                        drawSegment()
                        ctx.globalAlpha = 1
                    }
                }
                Text {
                    anchors.right: parent.right
                    anchors.top: plot.top
                    text: chart.rowData ? chart.rowData.top : ""
                    color: root.colors.muted
                    font.pixelSize: 9
                }
                Text {
                    anchors.right: parent.right
                    anchors.bottom: plot.bottom
                    text: chart.rowData ? chart.rowData.bottom : ""
                    color: root.colors.muted
                    font.pixelSize: 9
                }
            }
        }
        Item {
            width: parent.width
            height: 16
            Text {
                anchors.left: parent.left
                anchors.leftMargin: 2
                anchors.verticalCenter: parent.verticalCenter
                text: "−60 s"
                color: root.colors.muted
                font.pixelSize: 10
            }
            Text {
                anchors.right: parent.right
                anchors.rightMargin: 34
                anchors.verticalCenter: parent.verticalCenter
                text: "0 s"
                color: root.colors.muted
                font.pixelSize: 10
            }
        }
    }
}
