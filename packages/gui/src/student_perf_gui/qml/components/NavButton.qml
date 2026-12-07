import QtQuick
import QtQuick.Controls
import QtQuick.Layouts

Button {
    id: control

    property string glyph: ""
    property bool active: false

    implicitHeight: 44
    leftPadding: 14
    rightPadding: 12
    padding: 0

    background: Rectangle {
        radius: 12
        color: control.active
            ? ui.accentSoft
            : (control.hovered ? ui.surfaceAlt : "transparent")

        Rectangle {
            visible: control.active
            width: 3
            height: 18
            radius: 1.5
            color: ui.accent
            anchors.verticalCenter: parent.verticalCenter
            anchors.left: parent.left
            anchors.leftMargin: 4
        }
    }

    contentItem: RowLayout {
        spacing: 10

        Text {
            text: control.glyph
            color: control.active ? ui.accent : ui.muted
            font.pixelSize: 13
        }

        Text {
            Layout.fillWidth: true
            text: control.text
            color: control.active ? ui.text : ui.muted
            font.pixelSize: 14
            font.weight: control.active ? Font.DemiBold : Font.Normal
            elide: Text.ElideRight
        }
    }
}
