#!/bin/bash
SCRIPT_DIR="$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )/.."
source "$SCRIPT_DIR/.venv/bin/activate"
"$SCRIPT_DIR/.venv/bin/python3" "$SCRIPT_DIR/plugin/touchify_web_engine/__server__.py"