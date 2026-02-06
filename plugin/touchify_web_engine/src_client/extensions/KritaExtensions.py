from krita import (
        Krita,
        Node)

from PyQt5.QtCore import (
        Qt,
        QEvent,
        QPoint,
        QPointF,
        QRect,
        QRectF,
        QTimer)

from PyQt5.QtGui import (
        QTransform,
        QPainter,
        QBrush,
        QColor,
        QPolygonF,
        QInputEvent,
        QCursor)

from PyQt5.QtWidgets import (
        QWidget,
        QMdiArea,
        QTextEdit,
        QAbstractScrollArea)


def get_q_view(view):
    window = view.window()
    q_window = window.qwindow()
    q_stacked_widget = q_window.centralWidget()
    q_mdi_area = q_stacked_widget.findChild(QMdiArea)
    for v, q_mdi_view in zip(window.views(), q_mdi_area.subWindowList()):
        if v == view:
            return q_mdi_view.widget()

def get_q_canvas(q_view):
    scroll_area = q_view.findChild(QAbstractScrollArea)
    viewport = scroll_area.viewport()
    for child in viewport.children():
        cls_name = child.metaObject().className()
        if cls_name.startswith('Kis') and ('Canvas' in cls_name):
            return child

def get_transform(view):
    def _offset(scroller):
        mid = (scroller.minimum() + scroller.maximum()) / 2.0
        return -(scroller.value() - mid)
    canvas = view.canvas()
    document = view.document()
    q_view = get_q_view(view)
    area = q_view.findChild(QAbstractScrollArea)
    zoom = (canvas.zoomLevel() * 72.0) / document.resolution()
    transform = QTransform()
    transform.translate(
            _offset(area.horizontalScrollBar()),
            _offset(area.verticalScrollBar()))
    transform.rotate(canvas.rotation())
    transform.scale(zoom, zoom)
    return transform
    
def get_cursor_in_document_coords() -> QPointF | None:
    app = Krita.instance()
    view = app.activeWindow().activeView()
    document = view.document()
    if document:
        q_view = get_q_view(view)
        q_canvas = get_q_canvas(q_view)    
        transform = get_transform(view)
        transform_inv, _ = transform.inverted()
        global_pos = QCursor.pos()
        local_pos = q_canvas.mapFromGlobal(global_pos)
        center = q_canvas.rect().center()
        return transform_inv.map(local_pos - QPointF(center)) + QPointF(0.5 * document.width(), 0.5 * document.height())

def get_position_in_document_coords(pos: QPoint) -> QPointF | None:
    app = Krita.instance()
    view = app.activeWindow().activeView()
    document = view.document()
    if document:
        q_view = get_q_view(view)
        q_canvas = get_q_canvas(q_view)    
        transform = get_transform(view)
        transform_inv, _ = transform.inverted()
        global_pos = pos
        local_pos = q_canvas.mapFromGlobal(global_pos)
        center = q_canvas.rect().center()
        return transform_inv.map(local_pos - QPointF(center)) + QPointF(0.5 * document.width(), 0.5 * document.height())

def get_cursor_in_layer_coords(node: Node) -> QPoint | None:
    canvas_position = get_cursor_in_document_coords()
    if not canvas_position: return None

    layer_position = node.bounds().topLeft()
    layer_width = node.bounds().width()
    layer_height = node.bounds().height()
    
    relative_position = canvas_position - QPointF(layer_position)
    if relative_position.x() < 0: relative_position.setX(0)
    if relative_position.y() < 0: relative_position.setY(0)
    if relative_position.x() > layer_width: relative_position.setX(layer_width)
    if relative_position.y() > layer_height: relative_position.setY(layer_height)
    return relative_position.toPoint()

def get_position_in_layer_coords(pos: QPoint, node: Node, no_clamp: bool = False) -> QPoint | None:
    canvas_position = get_position_in_document_coords(pos)
    if not canvas_position: return None

    layer_position = node.bounds().topLeft()
    layer_width = node.bounds().width()
    layer_height = node.bounds().height()
    
    relative_position = canvas_position - QPointF(layer_position)
    if not no_clamp:
        if relative_position.x() < 0: relative_position.setX(0)
        if relative_position.y() < 0: relative_position.setY(0)
        if relative_position.x() > layer_width: relative_position.setX(layer_width)
        if relative_position.y() > layer_height: relative_position.setY(layer_height)
    return relative_position.toPoint()


def is_mouse_within_layer(node: Node) -> bool:
    canvas_position = get_cursor_in_document_coords()
    if not canvas_position: return False

    return node.bounds().contains(canvas_position.toPoint())


