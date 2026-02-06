from enum import Enum
from touchify_web_engine.src_common.helpers.EnumStr import EnumStr
from touchify_web_engine.src_common.messages.AbstractResponse import AbstractResponse
from PyQt5.QtGui import *
from PyQt5.QtCore import *
from PyQt5.QtNetwork import *

class InputResponse(AbstractResponse):

    COMMAND = "input_msg"

    class InputTypes(EnumStr):
        Nothing="none"

        MouseMove="mouse_move"
        MousePress="mouse_press"
        MouseRelease="mouse_release"
        MouseDoubleClick="mouse_double_click"

        KeyRelease="key_release"
        KeyPress="key_press"

        ScrollWheel="scroll_wheel"

        @staticmethod
        def get_type(type: str):
            mouse_types = [
                InputResponse.InputTypes.MouseMove,
                InputResponse.InputTypes.MouseDoubleClick,
                InputResponse.InputTypes.MousePress,
                InputResponse.InputTypes.MouseRelease,
            ]

            key_types = [
                InputResponse.InputTypes.KeyPress,
                InputResponse.InputTypes.KeyRelease
            ]

            wheel_types = [
                InputResponse.InputTypes.ScrollWheel
            ]

            if type in mouse_types:
                return "mouse"
            elif type in key_types:
                return "key"
            elif type in wheel_types:
                return "wheel"
            else:
                return "none"

    def __init__(self):
        self.input_type: str = "none"
        self.mouse_x: float = 0
        self.mouse_y: float = 0
        self.mouse_buttons: Qt.MouseButtons = None
        self.mouse_button: Qt.MouseButton = None
        self.mouse_modifiers: Qt.KeyboardModifiers = None

        self.key_code: int = 0
        self.key_modifiers: Qt.KeyboardModifiers = None
        self.key_native_scan_code: int = 0
        self.key_native_virtual_key: int = 0
        self.key_native_modifiers: int = 0
        self.key_text: str | None = None
        self.key_autorep: bool = False
        self.key_count: int = 0


        self.wheel_pos_x: float = 0
        self.wheel_pos_y: float = 0
        self.wheel_globalPos_x: float = 0
        self.wheel_globalPos_y: float = 0
        self.wheel_pixelDelta_x: int = 0
        self.wheel_pixelDelta_y: int = 0
        self.wheel_angleDelta_x: int = 0
        self.wheel_angleDelta_y: int = 0
        self.wheel_buttons: Qt.MouseButtons = None
        self.wheel_modifiers: Qt.KeyboardModifiers = None
        self.wheel_phase: Qt.ScrollPhase = None
        self.wheel_inverted: bool = False
        self.wheel_source: Qt.MouseEventSource = None

    @staticmethod
    def create(type: InputTypes, event: QMouseEvent | QKeyEvent | QWheelEvent):

        if isinstance(event, QMouseEvent):
            self = InputResponse()
            self.input_type = type
            self.mouse_x = event.localPos().x()
            self.mouse_y = event.localPos().y()
            self.mouse_buttons = event.buttons()
            self.mouse_button = event.button()
            self.mouse_modifiers = event.modifiers()
            return self
        elif isinstance(event, QKeyEvent):
            self = InputResponse()
            self.input_type = type
            self.key_code = event.key()
            self.key_modifiers = event.modifiers()
            self.key_native_scan_code = event.nativeScanCode()
            self.key_native_virtual_key = event.nativeVirtualKey()
            self.key_native_modifiers = event.nativeModifiers()
            self.key_text = event.text()
            self.key_autorep = event.isAutoRepeat()
            self.key_count = event.count()
            return self
        elif isinstance(event, QWheelEvent):
            self = InputResponse()
            self.input_type = type
            self.wheel_pos_x = event.posF().x()
            self.wheel_pos_y = event.posF().y()
            self.wheel_globalPos_x = event.globalPosF().x()
            self.wheel_globalPos_y = event.globalPosF().y()
            self.wheel_pixelDelta_x = event.pixelDelta().x()
            self.wheel_pixelDelta_y = event.pixelDelta().y()
            self.wheel_angleDelta_x = event.angleDelta().x()
            self.wheel_angleDelta_y = event.angleDelta().y()
            self.wheel_buttons = event.buttons()
            self.wheel_modifiers = event.modifiers()
            self.wheel_phase = event.phase()
            self.wheel_inverted = event.inverted()
            self.wheel_source = event.source()
            return self
        else:
            return None
        
    def setCoordinates(self, pos: QPoint | None):
        if not pos: return
        
        self.mouse_x = pos.x()
        self.mouse_y = pos.y()
        
    def getEvent(self):
        match self.input_type:
            case InputResponse.InputTypes.MouseMove:
                return QMouseEvent(QEvent.Type.MouseMove, QPointF(self.mouse_x, self.mouse_y), self.mouse_button, self.mouse_buttons, self.mouse_modifiers)
            case InputResponse.InputTypes.MouseDoubleClick:
                return QMouseEvent(QEvent.Type.MouseButtonDblClick, QPointF(self.mouse_x, self.mouse_y), self.mouse_button, self.mouse_buttons, self.mouse_modifiers)
            case InputResponse.InputTypes.MousePress:
                return QMouseEvent(QEvent.Type.MouseButtonPress, QPointF(self.mouse_x, self.mouse_y), self.mouse_button, self.mouse_buttons, self.mouse_modifiers)
            case InputResponse.InputTypes.MouseRelease:
                return QMouseEvent(QEvent.Type.MouseButtonRelease, QPointF(self.mouse_x, self.mouse_y), self.mouse_button, self.mouse_buttons, self.mouse_modifiers)
            case InputResponse.InputTypes.KeyPress:
                return QKeyEvent(QEvent.Type.KeyPress, self.key_code, self.key_modifiers, self.key_native_scan_code, self.key_native_virtual_key, self.key_native_modifiers, self.key_text, self.key_autorep, self.key_count)
            case InputResponse.InputTypes.KeyRelease:
                return QKeyEvent(QEvent.Type.KeyRelease, self.key_code, self.key_modifiers, self.key_native_scan_code, self.key_native_virtual_key, self.key_native_modifiers, self.key_text, self.key_autorep, self.key_count)
            case InputResponse.InputTypes.ScrollWheel:
                return QWheelEvent(QPointF(self.wheel_pos_x, self.wheel_pos_y), QPointF(self.wheel_globalPos_x, self.wheel_globalPos_y), QPoint(self.wheel_pixelDelta_x, self.wheel_pixelDelta_y), QPoint(self.wheel_angleDelta_x, self.wheel_angleDelta_y), self.wheel_buttons, self.wheel_modifiers, self.wheel_phase, self.wheel_inverted, self.wheel_source)
            case _:
                return None


    def encode(self, stream: QDataStream, sock: QTcpSocket) -> bool:
        try:
            mode = InputResponse.InputTypes.get_type(self.input_type)
            stream.writeQString(self.input_type)
            if mode == "mouse":
                stream.writeFloat(self.mouse_x)
                stream.writeFloat(self.mouse_y)
                stream.writeInt(int(self.mouse_buttons))
                stream.writeInt(int(self.mouse_button))
                stream.writeInt(int(self.mouse_modifiers))
            elif mode == "key":
                stream.writeInt(self.key_code)
                stream.writeInt(int(self.key_modifiers))
                stream.writeInt(self.key_native_scan_code)
                stream.writeInt(self.key_native_virtual_key)
                stream.writeInt(self.key_native_modifiers)
                stream.writeQString(self.key_text)
                stream.writeBool(self.key_autorep)
                stream.writeInt(self.key_count)
            elif mode == "wheel":
                stream.writeFloat(self.wheel_pos_x)
                stream.writeFloat(self.wheel_pos_y)
                stream.writeFloat(self.wheel_globalPos_x)
                stream.writeFloat(self.wheel_globalPos_y)
                stream.writeInt(self.wheel_pixelDelta_x)
                stream.writeInt(self.wheel_pixelDelta_y)
                stream.writeInt(self.wheel_angleDelta_x)
                stream.writeInt(self.wheel_angleDelta_y)
                stream.writeInt(int(self.wheel_buttons))
                stream.writeInt(int(self.wheel_modifiers))
                stream.writeInt(int(self.wheel_phase))
                stream.writeBool(self.wheel_inverted)
                stream.writeInt(int(self.wheel_source))
            else:
                return False
            return True
        except Exception as ex:
            print('Error encoding input', ex)
            return False
    
    @staticmethod
    def decode(size: int, data: bytes):
        try:
            byte_array = QByteArray(data)
            stream = QDataStream(byte_array)
            stream.setVersion(QDataStream.Version.Qt_5_15)
            
            result = InputResponse()
            result.input_type = stream.readQString()
            mode = InputResponse.InputTypes.get_type(result.input_type)
            if mode == "mouse":
                result.mouse_x = stream.readFloat()
                result.mouse_y = stream.readFloat()
                result.mouse_buttons = Qt.MouseButtons(stream.readInt())
                result.mouse_button = Qt.MouseButton(stream.readInt())
                result.mouse_modifiers = Qt.KeyboardModifiers(stream.readInt())
            elif mode == "key":
                result.key_code = stream.readInt()
                result.key_modifiers = Qt.KeyboardModifiers(stream.readInt())
                result.key_native_scan_code = stream.readInt()
                result.key_native_virtual_key = stream.readInt()
                result.key_native_modifiers = stream.readInt()
                result.key_text = stream.readQString()
                result.key_autorep = stream.readBool()
                result.key_count = stream.readInt()
            elif mode == "wheel":
                result.wheel_pos_x = stream.readFloat()
                result.wheel_pos_y = stream.readFloat()
                result.wheel_globalPos_x = stream.readFloat()
                result.wheel_globalPos_y = stream.readFloat()
                result.wheel_pixelDelta_x = stream.readInt()
                result.wheel_pixelDelta_y = stream.readInt()
                result.wheel_angleDelta_x = stream.readInt()
                result.wheel_angleDelta_y = stream.readInt()
                result.wheel_buttons = Qt.MouseButtons(stream.readInt())
                result.wheel_modifiers = Qt.KeyboardModifiers(stream.readInt())
                result.wheel_phase = Qt.ScrollPhase(stream.readInt())
                result.wheel_inverted = stream.readBool()
                result.wheel_source = Qt.MouseEventSource(stream.readInt())
            else:
                return False

            return result
        except Exception as ex:
            print('Error decoding input', ex)
            return None

    def command(self):
        return InputResponse.COMMAND
