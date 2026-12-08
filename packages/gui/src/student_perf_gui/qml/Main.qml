import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import "components"
import "pages"

ApplicationWindow {
    id: root

    width: 1320
    height: 860
    minimumWidth: 1120
    minimumHeight: 720
    visible: true
    title: "Прогноз успеваемости студентов"
    color: ui.bg

    property int currentPage: 0

    palette.windowText: ui.text
    palette.buttonText: ui.text
    palette.text: ui.text
    palette.base: ui.surface
    palette.alternateBase: ui.surfaceAlt
    palette.highlight: ui.accent
    palette.highlightedText: ui.dark ? "#07131f" : "#ffffff"
    palette.mid: ui.border

    Rectangle {
        anchors.fill: parent
        gradient: Gradient {
            GradientStop { position: 0.0; color: ui.bg }
            GradientStop { position: 1.0; color: ui.dark ? "#080e19" : "#e4ecf5" }
        }
    }

    Rectangle {
        width: 460
        height: 460
        radius: 230
        color: ui.accent
        opacity: 0.07
        x: root.width - 300
        y: -200
    }

    Rectangle {
        width: 340
        height: 340
        radius: 170
        color: ui.accent2
        opacity: 0.06
        x: -140
        y: root.height - 200
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.margins: 20
        spacing: 16

        RowLayout {
            Layout.fillWidth: true
            spacing: 16

            ColumnLayout {
                spacing: 2

                Text {
                    text: "Прогноз успеваемости"
                    color: ui.text
                    font.pixelSize: 22
                    font.weight: Font.Bold
                }
            }

            Item { Layout.fillWidth: true }

            Rectangle {
                implicitWidth: badge.implicitWidth + 24
                implicitHeight: 34
                radius: 10
                color: ui.surface
                border.width: 1
                border.color: ui.border

                RowLayout {
                    id: badge
                    anchors.centerIn: parent
                    spacing: 8

                    Rectangle {
                        width: 8
                        height: 8
                        radius: 4
                        color: ui.success
                    }

                    Text {
                        text: "Лучшая модель: " + backend.bestModelTitle
                        color: ui.text
                        font.pixelSize: 12
                    }
                }
            }

            Switch {
                text: "Тёмная тема"
                checked: ui.dark
                onToggled: ui.dark = checked
            }
        }

        RowLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 16

            Rectangle {
                Layout.preferredWidth: 220
                Layout.fillHeight: true
                radius: 18
                color: ui.surface
                border.width: 1
                border.color: ui.border

                ColumnLayout {
                    anchors.fill: parent
                    anchors.margins: 12
                    spacing: 6

                    Repeater {
                        model: [
                            { title: "Прогноз", glyph: "◈" },
                            { title: "Модели", glyph: "▤" },
                            { title: "OLAP", glyph: "◫" },
                            { title: "Признаки", glyph: "☰" },
                            { title: "Данные", glyph: "▦" }
                        ]

                        NavButton {
                            Layout.fillWidth: true
                            text: modelData.title
                            glyph: modelData.glyph
                            active: root.currentPage === index
                            onClicked: root.currentPage = index
                        }
                    }

                    Item { Layout.fillHeight: true }

                    Text {
                        Layout.alignment: Qt.AlignHCenter
                        text: backend.metrics.length + " модели · " + backend.dataTotal + " записей"
                        color: ui.muted
                        font.pixelSize: 11
                    }
                }
            }

            StackLayout {
                Layout.fillWidth: true
                Layout.fillHeight: true
                currentIndex: root.currentPage

                ForecastPage {}
                ModelsPage {}
                OlapPage {}
                FeaturesPage {}
                DataPage {}
            }
        }
    }
}
