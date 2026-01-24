
from krita import Krita, DockWidgetFactory, DockWidgetFactoryBase, DockWidget

DOCKER_TITLE = 'Web Engine Test'

class DockerTemplate(DockWidget):

    def __init__(self):
        super().__init__()
        self.setWindowTitle(DOCKER_TITLE)

    # notifies when views are added or removed
    # 'pass' means do not do anything
    def canvasChanged(self, canvas):
        pass


def install_docker():
    DOCKER_ID = 'template_docker'
    instance = Krita.instance()
    dock_widget_factory = DockWidgetFactory(DOCKER_ID,
                                            DockWidgetFactoryBase.DockRight,
                                            DockerTemplate)

    instance.addDockWidgetFactory(dock_widget_factory)