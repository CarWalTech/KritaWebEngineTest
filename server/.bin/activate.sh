#!/bin/bash
SCRIPT_DIR=$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )
SOURCE_DIR="$SCRIPT_DIR/../.."
ROOT_DIR="$SCRIPT_DIR/.."
# shellcheck disable=SC1091
source "$SOURCE_DIR/.venv/bin/activate"
"$SCRIPT_DIR/../../.venv/bin/python3" "$ROOT_DIR/client.py"