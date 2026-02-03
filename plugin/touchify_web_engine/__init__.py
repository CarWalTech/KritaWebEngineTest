



try:
    from krita import Krita, DockWidgetFactory, DockWidgetFactoryBase, DockWidget
    from touchify_web_engine.src_client.ViewDockWidget import ViewDockWidget
    DOCKER_ID = 'template_docker'
    instance = Krita.instance()
    dock_widget_factory = DockWidgetFactory(DOCKER_ID, DockWidgetFactoryBase.DockRight, ViewDockWidget)
    instance.addDockWidgetFactory(dock_widget_factory)
except:
    pass