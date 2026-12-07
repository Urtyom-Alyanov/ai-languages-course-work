import QtQuick
import QtQuick.Controls
import QtQuick.Layouts
import QtCharts
import "../components"

ScrollView {
    id: page

    clip: true
    contentWidth: availableWidth

    ColumnLayout {
        width: page.availableWidth
        spacing: 20

        Card {
            Layout.fillWidth: true
            title: "Сравнение моделей"
            subtitle: "Тестовая выборка 30% · random_state = 42"

            ColumnLayout {
                Layout.fillWidth: true
                spacing: 6

                RowLayout {
                    Layout.fillWidth: true
                    spacing: 12

                    Repeater {
                        model: ["Модель", "MSE", "RMSE", "R²", "Train R²"]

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
                    model: backend.metrics

                    Rectangle {
                        Layout.fillWidth: true
                        implicitHeight: 42
                        radius: 10
                        color: modelData.isBest ? ui.accentSoft : ui.surfaceAlt

                        RowLayout {
                            anchors.fill: parent
                            anchors.leftMargin: 12
                            anchors.rightMargin: 12
                            spacing: 12

                            Text {
                                Layout.fillWidth: true
                                Layout.preferredWidth: 3
                                text: (modelData.isBest ? "★ " : "") + modelData.title
                                color: modelData.isBest ? ui.accent : ui.text
                                font.pixelSize: 13
                                font.weight: modelData.isBest ? Font.DemiBold : Font.Normal
                                elide: Text.ElideRight
                            }

                            Text {
                                Layout.fillWidth: true
                                Layout.preferredWidth: 1
                                text: modelData.mse.toFixed(4)
                                color: ui.text
                                font.pixelSize: 12
                            }

                            Text {
                                Layout.fillWidth: true
                                Layout.preferredWidth: 1
                                text: modelData.rmse.toFixed(4)
                                color: ui.text
                                font.pixelSize: 12
                            }

                            Text {
                                Layout.fillWidth: true
                                Layout.preferredWidth: 1
                                text: modelData.r2.toFixed(4)
                                color: modelData.isBest ? ui.success : ui.text
                                font.pixelSize: 12
                                font.weight: modelData.isBest ? Font.DemiBold : Font.Normal
                            }

                            Text {
                                Layout.fillWidth: true
                                Layout.preferredWidth: 1
                                text: modelData.trainR2.toFixed(4)
                                color: ui.muted
                                font.pixelSize: 12
                            }
                        }
                    }
                }
            }
        }

        GridLayout {
            Layout.fillWidth: true
            columns: 2
            columnSpacing: 20
            rowSpacing: 20

            Repeater {
                model: backend.scatter

                Card {
                    Layout.fillWidth: true
                    Layout.preferredHeight: 360
                    title: modelData.title
                    subtitle: "Фактический CGPA против прогноза"

                    ChartView {
                        id: chart
                        Layout.fillWidth: true
                        Layout.fillHeight: true
                        backgroundColor: "transparent"
                        legend.visible: false
                        margins { top: 4; bottom: 0; left: 0; right: 0 }

                        ValueAxis {
                            id: xAxis
                            min: 0.5
                            max: 5.5
                            tickCount: 6
                            labelFormat: "%.0f"
                            labelsColor: ui.muted
                            gridLineColor: ui.grid
                            lineVisible: false
                        }

                        ValueAxis {
                            id: yAxis
                            min: 0.5
                            max: 5.5
                            tickCount: 6
                            labelFormat: "%.0f"
                            labelsColor: ui.muted
                            gridLineColor: ui.grid
                            lineVisible: false
                        }

                        LineSeries {
                            id: ideal
                            axisX: xAxis
                            axisY: yAxis
                            color: ui.muted
                            width: 1
                            style: Qt.DashLine
                        }

                        ScatterSeries {
                            id: points
                            axisX: xAxis
                            axisY: yAxis
                            color: ui.chartColors[index % ui.chartColors.length]
                            borderColor: "transparent"
                            markerSize: 8
                        }

                        function rebuild() {
                            points.clear();
                            ideal.clear();
                            var data = modelData.points;
                            for (var i = 0; i < data.length; ++i)
                                points.append(data[i].x, data[i].y);
                            ideal.append(0.5, 0.5);
                            ideal.append(5.5, 5.5);
                        }

                        Component.onCompleted: rebuild()

                        Connections {
                            target: backend
                            function onDataChanged() { chart.rebuild(); }
                        }
                    }
                }
            }
        }

        Card {
            Layout.fillWidth: true
            Layout.preferredHeight: 330
            title: "Распределение ошибок"
            subtitle: "Факт − прогноз на тестовой выборке"

            ChartView {
                Layout.fillWidth: true
                Layout.fillHeight: true
                backgroundColor: "transparent"
                legend.visible: true
                legend.labelColor: ui.muted
                legend.alignment: Qt.AlignBottom
                margins { top: 4; bottom: 0; left: 0; right: 0 }

                BarSeries {
                    axisX: BarCategoryAxis {
                        categories: backend.residualLabels
                        labelsColor: ui.muted
                        gridVisible: false
                        lineVisible: false
                    }

                    axisY: ValueAxis {
                        min: 0
                        max: backend.residualMax
                        labelFormat: "%.0f"
                        labelsColor: ui.muted
                        gridLineColor: ui.grid
                        lineVisible: false
                    }

                    Repeater {
                        model: backend.residualSeries

                        BarSet {
                            label: modelData.title
                            values: modelData.counts
                            color: ui.chartColors[index % ui.chartColors.length]
                            borderColor: "transparent"
                        }
                    }
                }
            }
        }
    }
}
