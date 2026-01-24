import os
import sys
import subprocess
from pathlib import Path

def install_webapp():
    current_dir = Path(__file__).resolve().parent
    cmd = os.path.join(current_dir, '.bin', 'activate.sh')
    subprocess.run(['flatpak-spawn', '--host', cmd])