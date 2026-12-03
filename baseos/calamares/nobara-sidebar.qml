/* Nobara installer sidebar, in the look of the Tessel desktop.

   SPDX-FileCopyrightText: 2020 Adriaan de Groot <groot@kde.org>
   SPDX-FileCopyrightText: 2021 Anke Boersma <demm@kaosx.us>
   SPDX-License-Identifier: GPL-3.0-or-later

   Tessel's shared look (tessel-desktop crates/gtk/src/palette.rs and
   crates/core/src/look.rs): dark surfaces, #eeeeee text, the #69a7ff accent,
   8px corners on surfaces, selection as the accent at 18%. Keep the colors in
   step with stylesheet.qss and branding.desc's style section.

   Each step is a row: a number badge (a check mark once done) and the step's
   name. The current step is an accent pill.
*/
import io.calamares.ui 1.0
import io.calamares.core 1.0

import QtQuick 2.15
import QtQuick.Layouts 1.15

Rectangle {
    id: sideBar
    color: Branding.styleString( Branding.SidebarBackground )
    anchors.fill: parent

    QtObject {
        id: look
        readonly property color text: "#eeeeee"
        readonly property color secondaryText: "#a8abb3"
        readonly property color dimText: "#7d818b"
        readonly property color accent: "#69a7ff"
        readonly property color textOnAccent: "#08111f"
        readonly property color current: Qt.rgba( 105 / 255, 167 / 255, 1, 0.18 )
        readonly property color hover: Qt.rgba( 238 / 255, 238 / 255, 238 / 255, 0.09 )
        readonly property color line: Qt.rgba( 238 / 255, 238 / 255, 238 / 255, 0.10 )
        readonly property color badgeLine: Qt.rgba( 238 / 255, 238 / 255, 238 / 255, 0.28 )
        readonly property int radius: 8
    }

    ColumnLayout {
        anchors.fill: parent
        anchors.leftMargin: 10
        anchors.rightMargin: 10
        anchors.topMargin: 18
        anchors.bottomMargin: 10
        spacing: 2

        // Product: the Nobara mark and the release
        ColumnLayout {
            Layout.fillWidth: true
            Layout.bottomMargin: 18
            spacing: 8

            Image {
                Layout.alignment: Qt.AlignHCenter
                width: 64
                height: 64
                Layout.preferredWidth: 64
                Layout.preferredHeight: 64
                source: "file:/" + Branding.imagePath( Branding.ProductLogo )
                sourceSize.width: 128
                sourceSize.height: 128
                fillMode: Image.PreserveAspectFit
                smooth: true
                mipmap: true
            }
            Text {
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
                text: Branding.string( Branding.ShortVersionedName )
                color: look.text
                font.pointSize: 12
                font.weight: Font.DemiBold
                elide: Text.ElideRight
            }
            Text {
                Layout.fillWidth: true
                horizontalAlignment: Text.AlignHCenter
                text: qsTr( "Installer" )
                color: look.secondaryText
                font.pointSize: 9
            }
        }

        Rectangle {
            Layout.fillWidth: true
            Layout.bottomMargin: 10
            height: 1
            color: look.line
        }

        // The steps; they scroll when the window is too short for all of them
        ListView {
            id: steps
            Layout.fillWidth: true
            Layout.fillHeight: true
            model: ViewManager
            spacing: 2
            clip: true
            interactive: contentHeight > height
            boundsBehavior: Flickable.StopAtBounds
            currentIndex: ViewManager.currentStepIndex
            highlightFollowsCurrentItem: false
            onCurrentIndexChanged: positionViewAtIndex( currentIndex, ListView.Contain )

            delegate: Rectangle {
                id: step
                readonly property bool isCurrent: index == ViewManager.currentStepIndex
                readonly property bool isDone: index < ViewManager.currentStepIndex

                width: steps.width
                height: 36
                radius: look.radius
                color: isCurrent ? look.current : "transparent"

                RowLayout {
                    anchors.fill: parent
                    anchors.leftMargin: 8
                    anchors.rightMargin: 8
                    spacing: 10

                    Rectangle {
                        Layout.preferredWidth: 22
                        Layout.preferredHeight: 22
                        radius: 11
                        color: step.isCurrent ? look.accent : "transparent"
                        border.width: step.isCurrent ? 0 : 1
                        border.color: step.isDone ? look.accent : look.badgeLine

                        Text {
                            anchors.centerIn: parent
                            visible: !step.isDone
                            text: index + 1
                            color: step.isCurrent ? look.textOnAccent : look.dimText
                            font.pointSize: 8
                            font.weight: Font.Bold
                        }

                        // A drawn check mark: the UI font may have no glyph for one
                        Canvas {
                            anchors.fill: parent
                            visible: step.isDone
                            // a Canvas hidden at first is never painted otherwise
                            onVisibleChanged: if ( visible ) requestPaint()
                            onPaint: {
                                var ctx = getContext( "2d" )
                                ctx.reset()
                                ctx.strokeStyle = look.accent
                                ctx.lineWidth = 1.8
                                ctx.lineCap = "round"
                                ctx.lineJoin = "round"
                                ctx.beginPath()
                                ctx.moveTo( width * 0.30, height * 0.52 )
                                ctx.lineTo( width * 0.45, height * 0.67 )
                                ctx.lineTo( width * 0.71, height * 0.36 )
                                ctx.stroke()
                            }
                        }
                    }

                    Text {
                        Layout.fillWidth: true
                        text: display
                        color: step.isCurrent ? look.text : ( step.isDone ? look.secondaryText : look.dimText )
                        font.pointSize: 10
                        font.weight: step.isCurrent ? Font.DemiBold : Font.Normal
                        elide: Text.ElideRight
                    }
                }
            }
        }

        // About, and Debug when Calamares runs with -d
        RowLayout {
            Layout.fillWidth: true
            spacing: 4

            Repeater {
                model: [ { label: qsTr( "About" ), shown: true, action: "about" },
                         { label: qsTr( "Debug" ), shown: typeof debug !== "undefined" && debug.enabled, action: "debug" } ]

                Rectangle {
                    visible: modelData.shown
                    Layout.fillWidth: true
                    Layout.preferredHeight: 30
                    radius: 6
                    color: metaMouse.containsMouse ? look.hover : "transparent"

                    Text {
                        anchors.centerIn: parent
                        text: modelData.label
                        color: metaMouse.containsMouse ? look.text : look.secondaryText
                        font.pointSize: 9
                    }
                    MouseArea {
                        id: metaMouse
                        anchors.fill: parent
                        hoverEnabled: true
                        cursorShape: Qt.PointingHandCursor
                        onClicked: modelData.action == "about" ? debug.about() : debug.toggle()
                    }
                }
            }
        }
    }
}
