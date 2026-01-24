

import os
import sys
import subprocess
from pathlib import Path

def install_webapp():
    current_dir = Path(__file__).resolve().parent
    cmd = os.path.join(current_dir, '.bin', 'activate.sh')
    subprocess.run(['flatpak-spawn', '--host', cmd])

# def install_webapp():
#     current_dir = Path(__file__).resolve().parent
#     plugin_dir = current_dir.parent

#     # Define the path to your virtual environment directory
#     # Replace 'my_venv' with the actual name of your venv folder
#     venv_name = f'{plugin_dir}/.venv' 

#     # Determine the correct Python executable path based on the operating system
#     if sys.platform == "win32":
#         python_executable = os.path.join(venv_name, 'Scripts', 'python.exe')
#         venv_executable = os.path.join(venv_name, 'Scripts', 'activate.bat')
#         venv_cmd = 'source'
#     else:
#         # Assuming POSIX system (Linux/macOS)
#         python_executable = os.path.join(venv_name, 'bin', 'python')
#         venv_executable = os.path.join(venv_name, 'bin', 'activate')
#         venv_cmd = 'source'

#     # The script you want to run
#     script_to_run = f"{current_dir}/client.py"

#     # Use subprocess.run to execute the script with the correct interpreter
#     try:
#         result = subprocess.run([python_executable, script_to_run], capture_output=True, text=True, check=True)
#         print("STDOUT:", result.stdout)
#         print("STDERR:", result.stderr)
#     except subprocess.CalledProcessError as e:
#         print(f"Script failed with error: {e.stderr}")
#     except FileNotFoundError:
#         print(f"Error: The Python executable '{python_executable}' was not found. Have you created and installed the virtual environment correctly?")
