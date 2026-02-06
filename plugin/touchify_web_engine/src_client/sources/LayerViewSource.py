import array

from typing import TYPE_CHECKING
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *

from touchify_web_engine.src_client.extensions.EventTypes import EventTypes
from touchify_web_engine.src_client.widgets.ViewManager import ViewManager
from touchify_web_engine.src_client.sources.AbstractViewSource import AbstractViewSource
from touchify_web_engine.src_common.messages.ImageRequestResponse import ImageRequestResponse
from touchify_web_engine.src_common.messages.InputResponse import InputResponse
from touchify_web_engine.src_client.client.ClientSocket import ClientSocket
from touchify_web_engine.src_common.messages.ImageResultResponse import ImageResultResponse
from touchify_web_engine.src_common.messages.ResizeResponse import ResizeResponse

if TYPE_CHECKING:
    from krita import Window as KritaWindow, Node, Document


class LayerViewSource(QObject, metaclass=AbstractViewSource):

    class InputWidget(QWidget):
        def __init__(self, parent: QOpenGLWidget, manager: ViewManager, source: "LayerViewSource"):
            super().__init__(parent)
            self.__manager = manager
            self.__source = source

            self.__drag_pos = None
            self._mouse_pos = None
            self._resizing = False
            self._resize_margin = 8  # Pixels from edge to trigger resize
            self._resize_direction = None

            self.setFixedSize(parent.size())
            self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
            self.setMouseTracking(True)
            self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground, True)
            self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
            self.setStyleSheet("background: transparent;")
            self.setVisible(True)

        def mousePosition(self, a0: QEvent = None, no_clamp: bool = False):
            from ..extensions.KritaExtensions import get_position_in_layer_coords
            edit_layer = self.__source.getEditLayer()
            if not edit_layer: return None

            if a0 == None:
                cursor_pos = QCursor.pos()
            elif isinstance(a0, QWheelEvent):
                cursor_pos = a0.globalPos()
            elif isinstance(a0, QMouseEvent):
                cursor_pos = a0.globalPos()
            else:
                cursor_pos = QCursor.pos()

            layer_pos = get_position_in_layer_coords(cursor_pos, edit_layer, no_clamp)
            return layer_pos
        
        def keyPressEvent(self, a0: QKeyEvent):
            if not self.__manager: return
            interaction_mode = self.__manager.getInteractionMode()
            if interaction_mode == ViewManager.InteractionModes.Interact:
                response = InputResponse.create(InputResponse.InputTypes.KeyPress, a0)
                response.setCoordinates(self.mousePosition(a0))
                self.__manager.sendMessage(response)
        
        def keyReleaseEvent(self, a0: QKeyEvent):
            if not self.__manager: return
            interaction_mode = self.__manager.getInteractionMode()
            if interaction_mode == ViewManager.InteractionModes.Interact:
                response = InputResponse.create(InputResponse.InputTypes.KeyRelease, a0)
                response.setCoordinates(self.mousePosition(a0))
                self.__manager.sendMessage(response)

        def wheelEvent(self, a0: QWheelEvent):
            if not self.__manager: return
            interaction_mode = self.__manager.getInteractionMode()
            if interaction_mode == ViewManager.InteractionModes.Interact:
                response = InputResponse.create(InputResponse.InputTypes.ScrollWheel, a0)
                response.setCoordinates(self.mousePosition(a0))
                self.__manager.sendMessage(response)
        

        def mouseDoubleClickEvent(self, a0: QMouseEvent):
            if not self.__manager: return
            interaction_mode = self.__manager.getInteractionMode()
            if interaction_mode == ViewManager.InteractionModes.Interact:
                response = InputResponse.create(InputResponse.InputTypes.MouseDoubleClick, a0)
                response.setCoordinates(self.mousePosition(a0))
                self.__manager.sendMessage(response)
        
        def mousePressEvent(self, a0: QMouseEvent):
            def interact():
                response = InputResponse.create(InputResponse.InputTypes.MousePress, a0)
                response.setCoordinates(self.mousePosition(a0))
                self.__manager.sendMessage(response)
            
            def move():
                if a0.button() == Qt.MouseButton.LeftButton:
                    self.__drag_pos = a0.globalPos() - self.__manager.pos()

            def resize():
                if a0.button() == Qt.MouseButton.LeftButton:
                    self._mouse_pos = self.mousePosition(a0)
                    self._resize_direction = self._get_resize_direction(self.mousePosition(a0, True))
                    if self._resize_direction: self._resizing = True

            if not self.__manager: return
            interaction_mode = self.__manager.getInteractionMode()
            if interaction_mode == ViewManager.InteractionModes.Interact: interact()
            elif interaction_mode == ViewManager.InteractionModes.Move: move()
            elif interaction_mode == ViewManager.InteractionModes.Resize: resize()


        def mouseReleaseEvent(self, a0: QMouseEvent):

            def interact():
                response = InputResponse.create(InputResponse.InputTypes.MouseRelease, a0)
                response.setCoordinates(self.mousePosition(a0))
                self.__manager.sendMessage(response)
            
            def move():
                if a0.button() == Qt.MouseButton.LeftButton:
                    self.__drag_pos = None

            def resize():
                if a0.button() == Qt.MouseButton.LeftButton:
                    self._resizing = False
                    self._resize_direction = None



            if not self.__manager: return
            interaction_mode = self.__manager.getInteractionMode()
            if interaction_mode == ViewManager.InteractionModes.Interact: interact()
            elif interaction_mode == ViewManager.InteractionModes.Move: move()
            elif interaction_mode == ViewManager.InteractionModes.Resize: resize()

        def mouseMoveEvent(self, a0: QMouseEvent):

            def interact():
                response = InputResponse.create(InputResponse.InputTypes.MouseMove, a0)
                response.setCoordinates(self.mousePosition(a0))
                self.__manager.sendMessage(response)
            
            def move():
                if a0.buttons() & Qt.MouseButton.LeftButton and self.__drag_pos is not None:
                    self.__manager.move(a0.globalPos() - self.__drag_pos)

            def resize():
                pos = self.mousePosition(a0, True)
                if self._resizing: self._resize_at_point(pos)
                #else: self._get_resize_cursor(pos)

            if not self.__manager: return
            interaction_mode = self.__manager.getInteractionMode()
            if interaction_mode == ViewManager.InteractionModes.Interact: interact()
            elif interaction_mode == ViewManager.InteractionModes.Move: move()
            elif interaction_mode == ViewManager.InteractionModes.Resize: resize()
        
        def _resize_at_point(self, pos: QPoint):
            diff = pos - self._mouse_pos
            geom = self.__manager.geometry()

            if "left" in self._resize_direction:
                geom.setLeft(geom.left() + diff.x())
            if "right" in self._resize_direction:
                geom.setRight(geom.right() + diff.x())
            if "top" in self._resize_direction:
                geom.setTop(geom.top() + diff.y())
            if "bottom" in self._resize_direction:
                geom.setBottom(geom.bottom() + diff.y())

            # Apply minimum size constraints
            if geom.width() >= self.__manager.minimumWidth() and geom.height() >= self.__manager.minimumHeight():
                self.__manager.setGeometry(geom)
                self._mouse_pos = pos  # Update for smooth resizing
        
        def _get_resize_cursor(self, pos: QPoint):
            # Change cursor shape when near edges
            direction = self._get_resize_direction(pos)
            if direction in ("top_left", "bottom_right"):
                self.setCursor(Qt.SizeFDiagCursor)
            elif direction in ("top_right", "bottom_left"):
                self.setCursor(Qt.SizeBDiagCursor)
            elif direction in ("left", "right"):
                self.setCursor(Qt.SizeHorCursor)
            elif direction in ("top", "bottom"):
                self.setCursor(Qt.SizeVerCursor)
            else:
                self.unsetCursor()

        def _get_resize_direction(self, pos):
            """Determine which edge/corner is being hovered over."""
            if not self.__manager: return None

            rect = self.__manager.rect()
            x, y, w, h = rect.x(), rect.y(), rect.width(), rect.height()
            margin = self._resize_margin

            left = pos.x() <= x + margin
            right = pos.x() >= x + w - margin
            top = pos.y() <= y + margin
            bottom = pos.y() >= y + h - margin

            if top and left:
                return "top_left"
            elif top and right:
                return "top_right"
            elif bottom and left:
                return "bottom_left"
            elif bottom and right:
                return "bottom_right"
            elif left:
                return "left"
            elif right:
                return "right"
            elif top:
                return "top"
            elif bottom:
                return "bottom"
            return None

    class AppInputHook(QObject):
        def __init__(self, parent: "LayerViewSource" = None):
            super().__init__(parent)
            self.__source: "LayerViewSource" = parent

        def mousePressSignal(self, obj: QObject, event: QEvent, editing_widget: QWidget):
            if obj == editing_widget.parentWidget() and not editing_widget.underMouse():
                event.ignore()
                return True
            if obj != editing_widget: 
                return False
            if not editing_widget.underMouse(): 
                return False
            
            print(f'Press At: {obj} | With: QEvent.Type.{EventTypes().as_string(event)}')
            editing_widget.mousePressEvent(event)
            event.ignore()
            return True
        
        def mouseReleaseSignal(self, obj: QObject, event: QEvent, editing_widget: QWidget):
            if obj == editing_widget.parentWidget() and not editing_widget.underMouse():
                event.ignore()
                return True
            if obj != editing_widget: 
                return False
            if not editing_widget.underMouse(): 
                return False
 
            print(f'Release At: {obj} | With: QEvent.Type.{EventTypes().as_string(event)}')
            editing_widget.mouseReleaseEvent(event)
            event.ignore()
            return True
        
        def mouseDoubleClickSignal(self, obj: QObject, event: QEvent, editing_widget: QWidget):

            if obj == editing_widget.parentWidget() and not editing_widget.underMouse():
                event.ignore()
                return True
            if obj != editing_widget: 
                return False   
            if not editing_widget.underMouse(): 
                return False
 
            editing_widget.mouseDoubleClickEvent(event)
            event.ignore()
            return True
        
        def mouseWheelSignal(self, obj: QObject, event: QEvent, editing_widget: QWidget):
            if not editing_widget.underMouse(): 
                return False
            else: 
                editing_widget.wheelEvent(event)
                event.ignore()
                return True

        def shortcutOverrideSignal(self, obj: QObject, event: QEvent, editing_widget: QWidget):
            if not editing_widget.underMouse(): 
                return False
            else: 
                event.accept()
                return True

        def keyPressSignal(self, obj: QObject, event: QEvent, editing_widget: QWidget):
            if not editing_widget.underMouse(): 
                return False
            else: 
                editing_widget.keyPressEvent(event)
                event.ignore()
                return True

        def keyReleaseSignal(self, obj: QObject, event: QEvent, editing_widget: QWidget):
            if not editing_widget.underMouse(): 
                return False
            else: 
                editing_widget.keyReleaseEvent(event)
                event.ignore()
                return True

        def eventFilter(self, obj: QObject, event: QEvent):
            editing_widget = self.__source.getEditingWidget()
            if not editing_widget: return False
            event_type = event.type()

            match event_type:
                case QEvent.Type.MouseButtonPress:
                    return self.mousePressSignal(obj, event, editing_widget)
                case QEvent.Type.MouseButtonRelease:
                    return self.mouseReleaseSignal(obj, event, editing_widget)
                case QEvent.Type.MouseButtonDblClick:
                    return self.mouseDoubleClickSignal(obj, event, editing_widget)
                case QEvent.Type.Wheel:
                    return self.mouseWheelSignal(obj, event, editing_widget)
                case QEvent.Type.KeyPress:
                    return self.keyPressSignal(obj, event, editing_widget)
                case QEvent.Type.KeyRelease:
                    return self.keyReleaseSignal(obj, event, editing_widget)
                case QEvent.Type.ShortcutOverride:
                    return self.shortcutOverrideSignal(obj, event, editing_widget)
                case _:
                    return False

    EDIT_LAYER_NAME: str = "WEB_VIEW_LAYER"
    CANVAS_EDITING_IGNORED_EVENTS = [
        QEvent.Type.MouseButtonPress,
        QEvent.Type.MouseButtonRelease,
        QEvent.Type.MouseButtonDblClick,
        QEvent.Type.KeyPress,
        QEvent.Type.KeyRelease,
        QEvent.Type.Wheel
    ]

    def __init__(self, parent: QWidget = None):
        super().__init__(parent)

        
        self.__is_krita_installed: bool = False
        self.__is_enabled: bool = False

        self.__manager: ViewManager = ViewManager(self)
        self.__manager.timerTicked.connect(self.onTimerTicked)
        self.__manager.setSource(self)

        self.__active_window: "KritaWindow" = None
        self.__active_canvas: QOpenGLWidget = None
        self.__active_document: "Document" = None

        self.__editing_image: QImage = None
        self.__editing_layer: "Node" = None
        self.__editing_widget: QWidget = None
        self.__editing_hook = LayerViewSource.AppInputHook(self)

    #region Get/Set Functions

    def setEnabled(self, enabled: bool):
        if self.__is_enabled != enabled:
            self.__is_enabled = enabled
            

        if self.__is_enabled and not self.__editing_widget:
            self.__editing_widget = LayerViewSource.InputWidget(self.__active_canvas, self.__manager, self)  

        if not self.__is_enabled and self.__editing_widget:
            self.__editing_widget.deleteLater()
            self.__editing_widget = None
    
    def getEnabled(self):
        if not self.__is_krita_installed: 
            try:
                from krita import Krita
                self.__active_window = Krita.instance().activeWindow()
                QApplication.instance().installEventFilter(self.__editing_hook)
                viewChanged: pyqtBoundSignal = self.__active_window.activeViewChanged
                viewChanged.connect(self.onViewChanged)
                self.__is_krita_installed = True
            except:
                pass

        document = self.getDocument()
        layer = self.getEditLayer()

        if not self.__active_canvas:
            is_enabled = False
        elif not document: 
            is_enabled = False
        elif not layer: 
            is_enabled = False
        elif not self.__editing_image: 
            is_enabled = False
        elif not document.activeNode() == layer: 
            is_enabled = False
        else:
            is_enabled = True
        self.setEnabled(is_enabled)
        return is_enabled

    def getImage(self):
        return self.__editing_image

    def setImage(self, img: QImage):
        self.__editing_image = img

    def getManager(self):
        return self.__manager
    
    def getDocument(self):
        try:
            from krita import Krita
            document = Krita.instance().activeDocument()
            if document != self.__active_document:
                self.__active_document = document
            return document
        except:
            return None

    def getEditLayer(self):
        try:
            document = self.getDocument()
            if not document: layer = None
            else: layer: "Node" = document.nodeByName(LayerViewSource.EDIT_LAYER_NAME)
            if layer != self.__editing_layer:
                self.__editing_layer = layer
            return layer
        except:
            return None

    def getEditingWidget(self) -> "LayerViewSource.InputWidget":
        return self.__editing_widget

    #endregion

    #region Signals

    def onViewChanged(self):
        if self.__active_canvas != None:
            self.__active_canvas.removeEventFilter(self)
            self.__active_canvas = None
            self.getEnabled()

        mdi_area = self.__active_window.qwindow().findChild(QMdiArea)
        if not mdi_area: return

        mdi_subwindow = mdi_area.currentSubWindow()
        if not mdi_subwindow: return

        view_container = next((w for w in mdi_subwindow.findChildren(QWidget) if w.metaObject().className() == 'KisView'), None)
        if not view_container: return
        
        active_canvas = next((w for w in view_container.findChildren(QOpenGLWidget) if w.metaObject().className() == 'KisOpenGLCanvas2'), None)
        if not active_canvas: return
        
        self.__active_canvas = active_canvas
        self.__active_canvas.installEventFilter(self)

    def onTimerTicked(self):
        self.onPaintEvent()

    def onPaintEvent(self):
        try:

            enabled = self.getEnabled()
            if not enabled: return

            layer = self.getEditLayer()
            if not layer: return

            document = self.getDocument()
            if not document: return

            layer_x = layer.bounds().x()
            layer_y = layer.bounds().y()
            layer_width = layer.bounds().width()
            layer_height = layer.bounds().height()


            img_x = self.__manager.getX()
            img_y = self.__manager.getY()
            img_width = self.__editing_image.width()
            img_height = self.__editing_image.height()

            layer.setLocked(True)

            if img_x != layer_x or img_y != layer_y or img_width != layer_width or img_height != layer_height:
                empty_data = array.array('B', [0] * (layer_width * layer_height * 4))
                layer.setPixelData(empty_data.tobytes(), layer_x, layer_y, layer_width, layer_height)
                
            layer.setPixelData(bytearray(self.__editing_image.bits().asarray(self.__editing_image.byteCount())), img_x, img_y, img_width, img_height)
            document.refreshProjection()
        except Exception as ex:
            print('fail: ', ex)
            pass
    
    def onCanvasSizeChanged(self):
        if not self.__editing_widget: return
        self.__editing_widget.setFixedSize(self.__active_canvas.size())

    #endregion

    #region Events

    def eventFilter(self, obj: QObject, event: QEvent):
        if obj == self.__active_canvas:
            if event.type() in LayerViewSource.CANVAS_EDITING_IGNORED_EVENTS and self.__editing_widget:
                event.ignore()
                return True
            elif event.type() == QEvent.Type.Resize: 
                self.onCanvasSizeChanged()
        return False

    #endregion
   
