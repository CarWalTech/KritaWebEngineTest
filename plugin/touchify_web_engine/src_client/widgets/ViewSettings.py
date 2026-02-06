

import sys
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
from types import SimpleNamespace


from touchify_web_engine.src_client.sources.AbstractViewSource import AbstractViewSource
from touchify_web_engine.src_client.widgets.ViewManager import ViewManager
from touchify_web_engine.src_client.sources.LayerViewSource import LayerViewSource
from touchify_web_engine.src_client.client.ClientSocket import ClientSocket

DOCKER_TITLE = 'Web Engine Test'

class ViewSettings(QWidget):

    class InteractionModeGroup(QWidget):

        valueChanged = pyqtSignal(int)

        def __init__(self, parent: QWidget = None):
            super().__init__(parent)

            # Main layout
            main_layout = QVBoxLayout()

            # Create group box
            group_box = QGroupBox("Interaction Mode:")
            group_layout = QVBoxLayout()

            # Create radio buttons
            self.radio1 = QRadioButton("Interact")
            self.radio2 = QRadioButton("Move")
            self.radio3 = QRadioButton("Resize")

            # Add to layout
            group_layout.addWidget(self.radio1)
            group_layout.addWidget(self.radio2)
            group_layout.addWidget(self.radio3)

            # Set default selection
            self.radio1.setChecked(True)

            # Assign layout to group box
            group_box.setLayout(group_layout)

            # Create a QButtonGroup to manage radio buttons
            self.button_group = QButtonGroup(self)
            self.button_group.setExclusive(True)
            self.button_group.buttonToggled.connect(self.onButtonToggled)
            self.button_group.addButton(self.radio1, ViewManager.InteractionModes.Interact)
            self.button_group.addButton(self.radio2, ViewManager.InteractionModes.Move)
            self.button_group.addButton(self.radio3, ViewManager.InteractionModes.Resize)

            # Add widgets to main layout
            main_layout.addWidget(group_box)
            self.setLayout(main_layout)

        def onButtonToggled(self, id: int, checked: bool):
            if self.button_group.checkedButton():
                self.valueChanged.emit(self.button_group.checkedId())

        def setValue(self, value: ViewManager.InteractionModes):
            button = self.button_group.button(value)
            if button: button.setChecked(True)

        def getValue(self):
            """Show which radio button is selected."""
            selected_id = self.button_group.checkedId()
            selected_button = self.button_group.checkedButton()
            if selected_button: return selected_id
            else: return ViewManager.DEFAULT_INTERACTION_MODE

    def __init__(self, parent: QWidget = None):
        super().__init__(parent)
        self.setContentsMargins(0,0,0,0)

        self.__source: AbstractViewSource = None

        self.ourLayout = QFormLayout(self)
        self.ourLayout.setContentsMargins(0,0,0,0)
        self.setLayout(self.ourLayout)

        self.connect_button = QPushButton(self)
        self.connect_button.setText("Connect...")
        self.connect_button.clicked.connect(self.onConnectRequested)
        self.ourLayout.addRow(self.connect_button)

        #self.interact_button = QPushButton(self)
        #self.interact_button.setText("Interact...")
        #self.interact_button.clicked.connect(self.onInteractRequested)
        #self.ourLayout.addRow(self.interact_button)

        self.refresh_rate_spinbox = QSpinBox(self)
        self.refresh_rate_spinbox.setMinimum(ViewManager.MIN_REFRESH_RATE)
        self.refresh_rate_spinbox.setMaximum(ViewManager.MAX_REFRESH_RATE)
        self.refresh_rate_spinbox.setValue(ViewManager.DEFAULT_REFRESH_RATE)
        self.refresh_rate_spinbox.valueChanged.connect(self.onRefreshRateChanged)
        self.ourLayout.addRow("Refresh Rate: ", self.refresh_rate_spinbox)

        self.view_x = QSpinBox(self)
        self.view_x.setMinimum(-2147483648)
        self.view_x.setMaximum(2147483647)
        self.view_x.setValue(0)
        self.view_x.valueChanged.connect(self.onViewXChanged)
        self.ourLayout.addRow("View X: ", self.view_x)

        self.view_y = QSpinBox(self)
        self.view_y.setMinimum(-2147483648)
        self.view_y.setMaximum(2147483647)
        self.view_y.setValue(0)
        self.view_y.valueChanged.connect(self.onViewYChanged)
        self.ourLayout.addRow("View Y: ", self.view_y)

        self.view_width = QSpinBox(self)
        self.view_width.setMinimum(ViewManager.MIN_VIEW_WIDTH)
        self.view_width.setMaximum(ViewManager.MAX_VIEW_WIDTH)
        self.view_width.setValue(ViewManager.DEFAULT_VIEW_WIDTH)
        self.view_width.valueChanged.connect(self.onViewWidthChanged)
        self.ourLayout.addRow("View Width: ", self.view_width)

        self.view_height = QSpinBox(self)
        self.view_height.setMinimum(ViewManager.MIN_VIEW_HEIGHT)
        self.view_height.setMaximum(ViewManager.MAX_VIEW_HEIGHT)
        self.view_height.setValue(ViewManager.DEFAULT_VIEW_HEIGHT)
        self.view_height.valueChanged.connect(self.onViewHeightChanged)
        self.ourLayout.addRow("View Width: ", self.view_height)

        self.view_interaction_mode = ViewSettings.InteractionModeGroup(self)
        self.view_interaction_mode.setValue(ViewManager.DEFAULT_INTERACTION_MODE)
        self.view_interaction_mode.valueChanged.connect(self.onViewInteractionModeChanged)
        self.ourLayout.addRow(self.view_interaction_mode)

    def setSource(self, abs: AbstractViewSource):
        self.__source = abs
        manager = self.getManager()
        if manager: manager.settingsRefreshRequested.connect(self.onSettingsChangedExternally)

    def getManager(self) -> ViewManager | None:
        if not self.__source: return None
        manager = self.__source.getManager()
        if not manager: return None
        return manager
    
    def onSettingsChangedExternally(self):
        self.view_x.blockSignals(True)
        self.view_y.blockSignals(True)
        self.view_width.blockSignals(True)
        self.view_height.blockSignals(True)
        self.refresh_rate_spinbox.blockSignals(True)
        self.view_interaction_mode.blockSignals(True)

        manager = self.getManager()
        if manager:
            self.view_x.setValue(manager.getX())
            self.view_y.setValue(manager.getY())
            self.view_width.setValue(manager.getWidth())
            self.view_height.setValue(manager.getHeight())
            self.refresh_rate_spinbox.setValue(manager.getRefreshRate())
            self.view_interaction_mode.setValue(manager.getInteractionMode())
        
        self.view_x.blockSignals(False)
        self.view_y.blockSignals(False)
        self.view_width.blockSignals(False)
        self.view_height.blockSignals(False)
        self.refresh_rate_spinbox.blockSignals(False)
        self.view_interaction_mode.blockSignals(False)

    def onViewInteractionModeChanged(self, val: int):
        manager = self.getManager()
        if not manager: return
        manager.blockSignals(True)
        manager.setInteractionMode(val)
        manager.blockSignals(False)
    
    def onViewXChanged(self, val: int):
        manager = self.getManager()
        if not manager: return
        manager.blockSignals(True)
        manager.setX(val)
        manager.blockSignals(False)

    def onViewYChanged(self, val: int):
        manager = self.getManager()
        if not manager: return
        manager.blockSignals(True)
        manager.setY(val)
        manager.blockSignals(False)

    def onViewWidthChanged(self, val: int):
        manager = self.getManager()
        if not manager: return
        manager.blockSignals(True)
        manager.setWidth(val)
        manager.blockSignals(False)

    def onViewHeightChanged(self, val: int):
        manager = self.getManager()
        if not manager: return
        manager.blockSignals(True)
        manager.setHeight(val)
        manager.blockSignals(False)

    def onRefreshRateChanged(self, val: int):
        manager = self.getManager()
        if not manager: return
        manager.blockSignals(True)
        manager.setRefreshRate(val)
        manager.blockSignals(False)

    def onInteractRequested(self):
        if self.getManager(): self.getManager().openViewport()

    def onConnectRequested(self):
        if self.getManager(): self.getManager().connect()


