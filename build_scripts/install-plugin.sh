#!/bin/bash
source "$( cd -- "$( dirname -- "${BASH_SOURCE[0]}" )" &> /dev/null && pwd )/zenv.env"

PLUGIN_NAME="touchify_web_engine"
PLUGIN_PATH="${KRITA_PATH:?}"/"${PLUGIN_NAME:?}"
find "$PLUGIN_PATH" ! -path "$PLUGIN_PATH" ! -name "registered_actions.action" -exec rm -r {} \;
cp "$ROOT_DIR/plugin/$PLUGIN_NAME.desktop" "${KRITA_PATH:?}/"
cp "$ROOT_DIR/plugin/$PLUGIN_NAME.action" "${KRITA_PATH:?}/"
cp -r "$ROOT_DIR/plugin/$PLUGIN_NAME" "${KRITA_PATH:?}/"




