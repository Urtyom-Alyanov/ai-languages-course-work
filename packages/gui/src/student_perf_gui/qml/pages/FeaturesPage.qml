import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtCharts
import "../components"

RowLayout {
    spacing: 20

    Card {
        Layout.fillWidth: true
        Layout.fillHeight: true
        title: "Признаки модели"
        subtitle: "Отобраны по корреляции с целевой переменной (|r| ≥ 0.2)"

        ColumnLayout {
            Layout.fillWidth: true
            spacing: 6

            RowLayout {
                Layout.fillWidth: true
                spacing: 12

                Repeater {
                    model: ["Признак", "Диапазон", "По умолчанию"]

                    Text {
                        Layout.fillWidth: true
                        Layout.preferredWidth: index === 0 ? 3 : 1
                        text: modelData
                        color: ui.muted
                        font.pixelSize: 11
                        font.weight: Font.DemiBold
                    }
                }
            }

            Repeater {
                model: backend.features

                Rectangle {
                    Layout.fillWidth: true
                    implicitHeight: 46
                    radius: 10
                    color: ui.surfaceAlt

                    RowLayout {
                        anchors.fill: parent
                        anchors.leftMargin: 12
                        anchors.rightMargin: 12
                        spacing: 12

                        Text {
                            Layout.fillWidth: true
                            Layout.preferredWidth: 3
                            text: modelData.title
                            color: ui.text
                            font.pixelSize: 13
                            elide: Text.ElideRight
                        }

                        Text {
                            Layout.fillWidth: true
                            Layout.preferredWidth: 1
                            text: modelData.minimum.toFixed(0) + "–" + modelData.maximum.toFixed(0)
                            color: ui.text
                            font.pixelSize: 12
                        }

                        Text {
                            Layout.fillWidth: true
                            Layout.preferredWidth: 1
                            text: modelData.default.toFixed(modelData.decimals)
                            color: ui.muted
                            font.pixelSize: 12
                        }
                    }
                }
            }

            Item { Layout.fillHeight: true }
        }
    }

    Card {
        Layout.preferredWidth: 470
        Layout.fillHeight: true
        title: "Вклад признаков"
        subtitle: backend.importanceCaption

        ComboBox {
            id: modelSelector
            Layout.fillWidth: true
            model: backend.importanceOptions
            textRole: "title"
            currentIndex: backend.importanceIndex
            onActivated: backend.setImportanceIndex(currentIndex)
        }

        ChartView {
            Layout.fillWidth: true
            Layout.fillHeight: true
            backgroundColor: "transparent"
            legend.visible: false
            margins { top: 0; bottom: 0; left: 0; right: 0 }

            HorizontalBarSeries {
                axisX: ValueAxis {
                    min: 0
                    max: backend.importanceMax
                    labelFormat: "%.2f"
                    labelsColor: ui.muted
                    gridLineColor: ui.grid
                    lineVisible: false
                }

                axisY: BarCategoryAxis {
                    categories: backend.importanceLabels
                    labelsColor: ui.text
                    gridVisible: false
                    lineVisible: false
                    labelsFont.pixelSize: 11
                }

                BarSet {
                    values: backend.importanceValues
                    color: ui.accent
                    borderColor: "transparent"
                }
            }
        }
    }
}
