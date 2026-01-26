import os
import sys


parent_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, parent_dir)

from touchify_web_engine.src.widgets.MainWindow import install_docker

install_docker()