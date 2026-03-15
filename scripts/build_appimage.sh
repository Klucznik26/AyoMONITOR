#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_PYTHON="${ROOT_DIR}/.venv/bin/python"
PYINSTALLER="${ROOT_DIR}/.venv/bin/pyinstaller"
TOOLS_DIR="${ROOT_DIR}/.build-tools"
APPDIR="${ROOT_DIR}/AppDir"
DIST_DIR="${ROOT_DIR}/dist"
BUILD_DIR="${ROOT_DIR}/build"
APPIMAGETOOL="${TOOLS_DIR}/appimagetool-x86_64.AppImage"
OUTPUT_NAME="AyoMONITOR-x86_64.AppImage"

if [[ ! -x "${VENV_PYTHON}" ]]; then
    echo "Missing virtualenv interpreter: ${VENV_PYTHON}" >&2
    exit 1
fi

if [[ ! -x "${PYINSTALLER}" ]]; then
    echo "Missing PyInstaller in .venv. Install it first." >&2
    exit 1
fi

if [[ ! -x "${APPIMAGETOOL}" ]]; then
    echo "Missing appimagetool in ${TOOLS_DIR}." >&2
    exit 1
fi

rm -rf "${APPDIR}" "${BUILD_DIR}" "${DIST_DIR}"

"${PYINSTALLER}" --noconfirm "${ROOT_DIR}/AyoMonitor.spec"

mkdir -p "${APPDIR}/usr/bin"
cp -a "${DIST_DIR}/AyoMONITOR/." "${APPDIR}/usr/bin/"
cp "${ROOT_DIR}/dist-assets/ayomonitor.desktop" "${APPDIR}/AyoMONITOR.desktop"
cp "${ROOT_DIR}/dist-assets/ayomonitor.svg" "${APPDIR}/ayomonitor.svg"

cat > "${APPDIR}/AppRun" <<'EOF'
#!/bin/sh
HERE="$(dirname "$(readlink -f "$0")")"
exec "${HERE}/usr/bin/AyoMONITOR" "$@"
EOF
chmod +x "${APPDIR}/AppRun"

ARCH=x86_64 "${APPIMAGETOOL}" --appimage-extract-and-run "${APPDIR}" "${ROOT_DIR}/${OUTPUT_NAME}"
echo "Built ${ROOT_DIR}/${OUTPUT_NAME}"
