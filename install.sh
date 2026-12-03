#!/bin/sh
set -eu

PROJECT_ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
INSTALL_ROOT=${DUCKBOX_INSTALL_ROOT:-"${HOME}/.local"}

install -d "$INSTALL_ROOT/bin" "$INSTALL_ROOT/lib"
cp -R "$PROJECT_ROOT/duckbox" "$INSTALL_ROOT/lib/"
install -m 755 "$PROJECT_ROOT/bin/duckbox" "$INSTALL_ROOT/bin/duckbox"

printf 'Installed DuckBox to %s/bin/duckbox\n' "$INSTALL_ROOT"