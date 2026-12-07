import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "../components"

Card {
    Layout.fillWidth: true
    Layout.fillHeight: true
    title: "Данные"
    subtitle: "Первые 30 записей из " + backend.dataTotal

    ColumnLayout {
        Layout.fillWidth: true
        Layout.fillHeight: true
        spacing: 6

        RowLayout {
            Layout.fillWidth: true
            spacing: 12

            Repeater {
                model: backend.dataColumns

                Text {
                    Layout.fillWidth: true
                    Layout.preferredWidth: 1
                    text: modelData
                    color: ui.muted
                    font.pixelSize: 11
                    font.weight: Font.DemiBold
                    elide: Text.ElideRight
                }
            }
        }

        ListView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            clip: true
            spacing: 2
            model: backend.dataRows

            delegate: Rectangle {
                id: row
                width: ListView.view.width
                height: 32
                radius: 8
                color: index % 2 === 0 ? ui.surfaceAlt : "transparent"

                property var rowData: modelData

                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 12
                    anchors.rightMargin: 12
                    spacing: 12

                    Repeater {
                        model: rowData

                        Text {
                            Layout.fillWidth: true
                            Layout.preferredWidth: 1
                            text: modelData
                            color: ui.text
                            font.pixelSize: 12
                            elide: Text.ElideRight
                        }
                    }
                }
            }
        }
    }
}
