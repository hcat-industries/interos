import QtQuick 2.0;
import calamares.slideshow 1.0;

Presentation
{
    id: presentation

    Timer {
        interval: 15000
        repeat: true
        onTriggered: presentation.goToNextSlide()
    }

    Slide {
        Image {
            id: slide1
            source: "slide-1.jpg"
            width: 467; height: 280
            fillMode: Image.PreserveAspectFit
            anchors.centerIn: parent
        }
        Text {
            anchors.horizontalCenter: slide1.horizontalCenter
            anchors.top: slide1.bottom
            anchors.topMargin: 12
            text: qsTr("InterOS 1.0 Dolomite Developer Preview<br/>Calm, open and made for people.")
            color: "#1c1416"
            font.pixelSize: 15
            wrapMode: Text.WordWrap
            width: 600
            horizontalAlignment: Text.Center
        }
    }

    Slide {
        Image {
            id: slide2
            source: "slide-2.jpg"
            width: 467; height: 280
            fillMode: Image.PreserveAspectFit
            anchors.centerIn: parent
        }
        Text {
            anchors.horizontalCenter: slide2.horizontalCenter
            anchors.top: slide2.bottom
            anchors.topMargin: 12
            text: qsTr("Inter Dock, Inter Identity Bar and InterOS Welcome<br/>make the desktop yours.")
            color: "#1c1416"
            font.pixelSize: 15
            wrapMode: Text.WordWrap
            width: 600
            horizontalAlignment: Text.Center
        }
    }

    Slide {
        Image {
            id: slide3
            source: "slide-3.jpg"
            width: 467; height: 280
            fillMode: Image.PreserveAspectFit
            anchors.centerIn: parent
        }
        Text {
            anchors.horizontalCenter: slide3.horizontalCenter
            anchors.top: slide3.bottom
            anchors.topMargin: 12
            text: qsTr("Powered by Debian 13 and GNOME 48.<br/>Made by Inter Computing.")
            color: "#1c1416"
            font.pixelSize: 15
            wrapMode: Text.WordWrap
            width: 600
            horizontalAlignment: Text.Center
        }
    }
}
