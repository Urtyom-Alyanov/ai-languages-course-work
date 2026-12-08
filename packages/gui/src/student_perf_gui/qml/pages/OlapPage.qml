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
            title: "OLAP-куб (срез)"
            subtitle: "Сводная агрегация по измерениям датасета. По умолчанию — как в Loginom: средний CGPA по типу стипендии."

            ColumnLayout {
                Layout.fillWidth: true
                spacing: 12

                GridLayout {
                    Layout.fillWidth: true
                    columns: 4
                    columnSpacing: 12
                    rowSpacing: 6

                    Text { text: "Строки (измерение)"; color: ui.muted; font.pixelSize: 11; font.weight: Font.DemiBold }
                    Text { text: "Столбцы (разрез)"; color: ui.muted; font.pixelSize: 11; font.weight: Font.DemiBold }
                    Text { text: "Мера"; color: ui.muted; font.pixelSize: 11; font.weight: Font.DemiBold }
                    Text { text: "Агрегация"; color: ui.muted; font.pixelSize: 11; font.weight: Font.DemiBold }

                    ComboBox {
                        Layout.fillWidth: true
                        model: backend.olapDimensions
                        currentIndex: Math.max(0, model.indexOf(backend.olapRowDim))
                        onActivated: backend.setOlapRowDim(currentText)
                    }

                    ComboBox {
                        id: colBox
                        Layout.fillWidth: true
                        property var options: ["(нет)"].concat(backend.olapDimensions)
                        model: options
                        currentIndex: {
                            var idx = options.indexOf(backend.olapColDim);
                            return idx >= 0 ? idx : 0;
                        }
                        onActivated: backend.setOlapColDim(currentIndex === 0 ? "" : currentText)
                    }

                    ComboBox {
                        Layout.fillWidth: true
                        model: backend.olapMeasures
                        currentIndex: Math.max(0, model.indexOf(backend.olapMeasure))
                        onActivated: backend.setOlapMeasure(currentText)
                    }

                    ComboBox {
                        Layout.fillWidth: true
                        model: backend.olapAggs
                        textRole: "title"
                        currentIndex: {
                            for (var i = 0; i < model.length; ++i)
                                if (model[i].name === backend.olapAgg) return i;
                            return 0;
                        }
                        onActivated: backend.setOlapAgg(model[currentIndex].name)
                    }
                }
            }
        }

        Card {
            Layout.fillWidth: true
            title: "Сводная таблица"
            subtitle: backend.olap.aggTitle + " · " + backend.olap.measure

            ColumnLayout {
                Layout.fillWidth: true
                spacing: 6

                RowLayout {
                    Layout.fillWidth: true
                    spacing: 8

                    Text {
                        Layout.preferredWidth: 180
                        text: backend.olap.rowDim
                        color: ui.muted
                        font.pixelSize: 11
                        font.weight: Font.DemiBold
                        elide: Text.ElideRight
                    }

                    Repeater {
                        model: backend.olap.colLabels || []

                        Text {
                            Layout.fillWidth: true
                            Layout.preferredWidth: 1
                            text: modelData
                            color: ui.muted
                            font.pixelSize: 11
                            font.weight: Font.DemiBold
                            horizontalAlignment: Text.AlignHCenter
                            elide: Text.ElideRight
                        }
                    }
                }

                Rectangle { Layout.fillWidth: true; height: 1; color: ui.border }

                Repeater {
                    model: backend.olap.rowLabels || []

                    Rectangle {
                        Layout.fillWidth: true
                        implicitHeight: 38
                        radius: 8
                        color: index % 2 === 0 ? ui.surfaceAlt : "transparent"

                        property int rowIndex: index
                        property var rowCells: (backend.olap.cells && backend.olap.cells[rowIndex]) ? backend.olap.cells[rowIndex] : []

                        RowLayout {
                            anchors.fill: parent
                            anchors.leftMargin: 10
                            anchors.rightMargin: 10
                            spacing: 8

                            Text {
                                Layout.preferredWidth: 170
                                text: modelData
                                color: ui.text
                                font.pixelSize: 12
                                font.weight: Font.DemiBold
                                elide: Text.ElideRight
                            }

                            Repeater {
                                model: rowCells

                                Text {
                                    Layout.fillWidth: true
                                    Layout.preferredWidth: 1
                                    text: modelData === null || modelData === undefined ? "—" : Number(modelData).toLocaleString(Qt.locale(), 'f', 3)
                                    color: ui.text
                                    font.pixelSize: 12
                                    horizontalAlignment: Text.AlignHCenter
                                }
                            }
                        }
                    }
                }
            }
        }

        Card {
            Layout.fillWidth: true
            Layout.preferredHeight: 360
            title: "Визуализация среза"
            subtitle: backend.olap.aggTitle + " по \"" + backend.olap.rowDim + "\""

            ChartView {
                Layout.fillWidth: true
                Layout.fillHeight: true
                backgroundColor: "transparent"
                legend.visible: false
                margins { top: 4; bottom: 0; left: 0; right: 0 }

                BarSeries {
                    axisX: BarCategoryAxis {
                        categories: backend.olap.chartLabels || []
                        labelsColor: ui.muted
                        gridVisible: false
                        lineVisible: false
                    }
                    axisY: ValueAxis {
                        min: 0
                        max: {
                            var vals = backend.olap.chartValues || [1];
                            var m = 0;
                            for (var i = 0; i < vals.length; ++i) if (vals[i] > m) m = vals[i];
                            return m > 0 ? m * 1.15 : 1;
                        }
                        labelFormat: "%.2f"
                        labelsColor: ui.muted
                        gridLineColor: ui.grid
                        lineVisible: false
                    }
                    BarSet {
                        label: backend.olap.aggTitle
                        values: backend.olap.chartValues || []
                        color: ui.accent
                        borderColor: "transparent"
                    }
                }
            }
        }
    }
}
