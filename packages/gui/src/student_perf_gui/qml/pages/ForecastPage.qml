import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtCharts
import "../components"

RowLayout {
    id: page
    spacing: 20

    function categoryColor(index) {
        if (index === undefined || index === null || isNaN(index))
            return ui.muted;
        var palette = [ui.danger, "#f97316", ui.warning, "#22c55e", ui.success];
        return palette[Math.max(0, Math.min(4, index))];
    }

    Card {
        Layout.fillHeight: true
        Layout.preferredWidth: 520
        title: "Входные признаки"
        subtitle: "Диапазоны и значения по умолчанию взяты из датасета"

        ColumnLayout {
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: 14

            Flickable {
                Layout.fillWidth: true
                Layout.fillHeight: true
                clip: true
                contentHeight: form.implicitHeight
                ScrollBar.vertical: ScrollBar {}

                ColumnLayout {
                    id: form
                    width: parent.width
                    spacing: 16

                    Repeater {
                        model: backend.features
                        delegate: ColumnLayout {
                            id: field
                            Layout.fillWidth: true
                            spacing: 2
                            property real current: modelData.default

                            RowLayout {
                                Layout.fillWidth: true
                                spacing: 10

                                Text {
                                    Layout.fillWidth: true
                                    text: modelData.title
                                    color: ui.text
                                    font.pixelSize: 13
                                    wrapMode: Text.WordWrap
                                }

                                Rectangle {
                                    radius: 8
                                    color: ui.accentSoft
                                    implicitWidth: valueText.implicitWidth + 18
                                    implicitHeight: 26

                                    Text {
                                        id: valueText
                                        anchors.centerIn: parent
                                        text: field.current.toFixed(modelData.decimals)
                                        color: ui.accent
                                        font.pixelSize: 12
                                        font.weight: Font.DemiBold
                                    }
                                }
                            }

                            Slider {
                                Layout.fillWidth: true
                                from: modelData.minimum
                                to: modelData.maximum
                                stepSize: modelData.step
                                value: field.current
                                onMoved: {
                                    field.current = value;
                                    backend.setValue(modelData.name, value);
                                }
                            }
                        }
                    }
                }
            }

            RowLayout {
                Layout.fillWidth: true
                spacing: 12

                Button {
                    id: predictButton
                    Layout.fillWidth: true
                    implicitHeight: 46
                    text: "Спрогнозировать"
                    onClicked: backend.predict()

                    background: Rectangle {
                        radius: 12
                        gradient: Gradient {
                            orientation: Gradient.Horizontal
                            GradientStop { position: 0.0; color: ui.accent }
                            GradientStop { position: 1.0; color: ui.accent2 }
                        }
                    }

                    contentItem: Text {
                        text: predictButton.text
                        color: ui.dark ? "#07131f" : "#ffffff"
                        font.pixelSize: 14
                        font.weight: Font.DemiBold
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                    }
                }

                Button {
                    id: resetButton
                    implicitHeight: 46
                    implicitWidth: 130
                    text: "Сбросить"
                    onClicked: backend.reset()

                    background: Rectangle {
                        radius: 12
                        color: "transparent"
                        border.width: 1
                        border.color: ui.border
                    }

                    contentItem: Text {
                        text: resetButton.text
                        color: ui.text
                        font.pixelSize: 14
                        horizontalAlignment: Text.AlignHCenter
                        verticalAlignment: Text.AlignVCenter
                    }
                }
            }
        }
    }

    ColumnLayout {
        Layout.fillWidth: true
        Layout.fillHeight: true
        spacing: 20

        Card {
            Layout.fillWidth: true
            Layout.preferredHeight: 210
            title: "Результат прогноза"

            RowLayout {
                Layout.fillWidth: true
                spacing: 24

                ColumnLayout {
                    spacing: 4

                    Text {
                        text: backend.hasPrediction ? backend.prediction.value.toFixed(2) : "—"
                        color: backend.hasPrediction ? ui.accent : ui.muted
                        font.pixelSize: 60
                        font.weight: Font.Bold
                    }

                    Text {
                        text: "CGPA за последний семестр"
                        color: ui.muted
                        font.pixelSize: 12
                    }
                }

                Item { Layout.fillWidth: true }

                Rectangle {
                    visible: backend.hasPrediction
                    radius: 14
                    property color chipColor: page.categoryColor(
                        backend.hasPrediction ? backend.prediction.categoryIndex : 0
                    )
                    color: Qt.rgba(chipColor.r, chipColor.g, chipColor.b, 0.16)
                    border.width: 1
                    border.color: Qt.rgba(chipColor.r, chipColor.g, chipColor.b, 0.5)
                    implicitWidth: chipText.implicitWidth + 28
                    implicitHeight: 44

                    Text {
                        id: chipText
                        anchors.centerIn: parent
                        text: backend.hasPrediction ? backend.prediction.category : ""
                        color: parent.chipColor
                        font.pixelSize: 14
                        font.weight: Font.DemiBold
                    }
                }
            }

            Text {
                Layout.fillWidth: true
                visible: !backend.hasPrediction
                text: "Задайте значения признаков и нажмите «Спрогнозировать»."
                color: ui.muted
                font.pixelSize: 12
                wrapMode: Text.WordWrap
            }
        }

        Card {
            Layout.fillWidth: true
            Layout.fillHeight: true
            title: "Распределение CGPA"
            subtitle: "Число студентов по диапазонам оценок"

            ChartView {
                Layout.fillWidth: true
                Layout.fillHeight: true
                backgroundColor: "transparent"
                legend.visible: false
                margins { top: 4; bottom: 0; left: 0; right: 0 }

                BarSeries {
                    axisX: BarCategoryAxis {
                        categories: backend.distributionLabels
                        labelsColor: ui.muted
                        gridVisible: false
                        lineVisible: false
                    }
                    axisY: ValueAxis {
                        min: 0
                        max: backend.distributionMax
                        labelFormat: "%.0f"
                        labelsColor: ui.muted
                        gridLineColor: ui.grid
                        lineVisible: false
                    }
                    BarSet {
                        label: "Студенты"
                        values: backend.distributionCounts
                        color: ui.accent
                        borderColor: "transparent"
                    }
                }
            }
        }
    }
}
