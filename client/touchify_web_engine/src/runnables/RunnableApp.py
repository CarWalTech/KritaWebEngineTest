from enum import Enum
import os
import sys
import subprocess
from pathlib import Path
from PyQt5.QtCore import *


from touchify_web_engine.src.runnables.RunnableSignals import RunnableSignals

class RunnableApp(QRunnable):

    class EnviornmentType(Enum):
        Windows=0
        OSX=1,
        Linux=2,
        Flatpak=3

    def __init__(self):
        super().__init__()
        self.popenArgs, self.shell_mode = self.get_args()
        self.signals = RunnableSignals()
        self.proc = None
        self.setAutoDelete(True)

    def get_enviornment(self):
        if sys.platform == "win32":
            return EnviornmentType.Windows
        elif sys.platform == 'linux':
            if 'FLATPAK_ID' in os.environ: return RunnableApp.EnviornmentType.Flatpak
            else: return RunnableApp.EnviornmentType.Linux
        elif sys.platform == "darwin":
            return EnviornmentType.OSX

    def get_args(self):
        try:
            environment = self.get_enviornment()
            current_dir = Path(__file__).resolve().parent.parent.parent

            match environment:
                case RunnableApp.EnviornmentType.Flatpak:
                    activate_script = os.path.join(current_dir, 'server', '.bin', 'activate.sh')
                    full_command = ['flatpak-spawn', '--host', activate_script]
                    shell_mode = False
                case RunnableApp.EnviornmentType.Linux:
                    activate_script = os.path.join(current_dir, 'server', '.bin', 'activate.sh')
                    full_command = [activate_script]
                    shell_mode = True
                case _:
                    raise Exception(f"Unsupported Platform: {environment}")
            
            return full_command, shell_mode
        except Exception:
            return None, False
        
    def run(self):
        subprocess.Popen(self.popenArgs, shell=self.shell_mode)
        #result = ''
        #try:
        #    self.proc = subprocess.Popen(self.popenArgs, shell=self.shell_mode)
        #    self.proc.wait()
        #except Exception as e:
        #    result = str(e)
        #self.signals.finished.emit(result)