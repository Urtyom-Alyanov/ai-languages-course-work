import QtQuick
import QtQuick.Layouts

Rectangle {
    id: card

    property string title: ""
    property string subtitle: ""
    property int contentSpacing: 12
    default property alias content: body.data

    color: ui.surface
    radius: 18
    border.width: 1
    border.color: ui.border
    clip: true
    implicitWidth: Math.max(200, content.implicitWidth + 40)
    implicitHeight: Math.max(160, content.implicitHeight + 40)

    ColumnLayout {
        id: content
        anchors.fill: parent
        anchors.margins: 20
        spacing: 14

        ColumnLayout {
            Layout.fillWidth: true
            spacing: 3
            visible: card.title.length > 0 || card.subtitle.length > 0

            Text {
                Layout.fillWidth: true
                text: card.title
                color: ui.text
                font.pixelSize: 16
                font.weight: Font.DemiBold
                wrapMode: Text.WordWrap
            }

            Text {
                Layout.fillWidth: true
                text: card.subtitle
                visible: card.subtitle.length > 0
                color: ui.muted
                font.pixelSize: 12
                wrapMode: Text.WordWrap
            }
        }

        ColumnLayout {
            id: body
            Layout.fillWidth: true
            Layout.fillHeight: true
            spacing: card.contentSpacing
        }
    }
}
