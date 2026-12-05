#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PYTHON="${PYTHON:-/usr/bin/python3}"
TOOLS_DIR="${ROOT_DIR}/.build-tools"
APPDIR="${ROOT_DIR}/AppDir"
DIST_DIR="${ROOT_DIR}/dist"
BUILD_DIR="${ROOT_DIR}/build"
APPIMAGETOOL="${TOOLS_DIR}/appimagetool-x86_64.AppImage"
OUTPUT_NAME="AyoMONITOR-x86_64.AppImage"

if ! command -v "${PYTHON}" >/dev/null 2>&1; then
    echo "Missing Python interpreter: ${PYTHON}" >&2
    exit 1
fi

if ! "${PYTHON}" -c 'import PIL, psutil, PySide6.QtQuickWidgets, PyInstaller'; then
    echo "Install the missing modules for ${PYTHON} (Pillow, psutil, PySide6, PyInstaller)." >&2
    exit 1
fi

if [[ ! -x "${APPIMAGETOOL}" ]]; then
    echo "Missing appimagetool in ${TOOLS_DIR}." >&2
    exit 1
fi

# Compile the titanium shader at build time, so the AppImage does not
# need Qt development tools on the target machine.
QSB="${QSB:-}"
if [[ -z "${QSB}" ]]; then
    # Prefer the distro's Qt tools with the distro's PySide6.
    for candidate in /usr/lib64/qt6/bin/qsb /usr/lib/qt6/bin/qsb; do
        if [[ -x "${candidate}" ]]; then QSB="${candidate}"; break; fi
    done
fi
if [[ -z "${QSB}" ]]; then
    QSB="$(command -v qsb || command -v pyside6-qsb || true)"
fi
if [[ -z "${QSB}" ]]; then
    echo "Missing Qt shader compiler (pyside6-qsb or qsb)." >&2
    exit 1
fi
SHADER_DIR="$(mktemp -d)"
trap 'rm -rf "${SHADER_DIR}"' EXIT
"${QSB}" --glsl "300 es,330" --hlsl 50 --msl 12 \
    -o "${SHADER_DIR}/carbon.frag.qsb" "${ROOT_DIR}/gui/qml/carbon.frag"
cd "${ROOT_DIR}"
rm -rf "${APPDIR}" "${BUILD_DIR}" "${DIST_DIR}"
AYOMONITOR_PACKAGED_SHADER="${SHADER_DIR}/carbon.frag.qsb" \
    "${PYTHON}" -m PyInstaller --noconfirm "${ROOT_DIR}/AyoMonitor.spec"

mkdir -p "${APPDIR}/usr/bin"
cp -a "${DIST_DIR}/AyoMONITOR/." "${APPDIR}/usr/bin/"
cp "${ROOT_DIR}/dist-assets/ayomonitor.desktop" "${APPDIR}/AyoMONITOR.desktop"
cp "${ROOT_DIR}/assets/ayomonitor.png" "${APPDIR}/ayomonitor.png"
ln -s ayomonitor.png "${APPDIR}/.DirIcon"

cat > "${APPDIR}/AppRun" <<'EOF'
#!/bin/sh
HERE="$(dirname "$(readlink -f "$0")")"
exec "${HERE}/usr/bin/AyoMONITOR" "$@"
EOF
chmod +x "${APPDIR}/AppRun"

ARCH=x86_64 "${APPIMAGETOOL}" --appimage-extract-and-run "${APPDIR}" "${ROOT_DIR}/${OUTPUT_NAME}"
echo "Built ${ROOT_DIR}/${OUTPUT_NAME}"
