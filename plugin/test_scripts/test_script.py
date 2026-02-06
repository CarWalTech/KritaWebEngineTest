from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from krita import *

def test_a():
    __window = Krita.instance().activeWindow()

    mdi_area = __window.qwindow().findChild(QMdiArea)
    if not mdi_area: return

    mdi_subwindow = mdi_area.currentSubWindow()
    if not mdi_subwindow: 
        print('fail: mdi_subwindow')
        return

    view_container = next((w for w in mdi_subwindow.findChildren(QWidget) if w.metaObject().className() == 'KisView'), None)
    if not view_container: 
        print('fail: view_container')
        return

    active_canvas = next((w for w in view_container.findChildren(QOpenGLWidget) if w.metaObject().className() == 'KisOpenGLCanvas2'), None)
    if not active_canvas: 
        print('fail: canvas')
        return

    __active_canvas = active_canvas

def test_b():
    __window = Krita.instance().activeWindow()
    focus = __window.qwindow().focusWidget()
    print(focus)

QTimer.singleShot(2000, test_b)