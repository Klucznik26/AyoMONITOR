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

# Compile the titanium shader at build time, so the AppImage does not
# need Qt development tools on the target machine.
QSB=""
for candidate in "${ROOT_DIR}/.venv/bin/pyside6-qsb" "${ROOT_DIR}/.venv/bin/qsb"; do
    if [[ -x "${candidate}" ]]; then QSB="${candidate}"; break; fi
done
if [[ -z "${QSB}" ]]; then
    QSB="$(command -v pyside6-qsb || command -v qsb || true)"
fi
if [[ -z "${QSB}" ]]; then
    for candidate in /usr/lib64/qt6/bin/qsb /usr/lib/qt6/bin/qsb; do
        if [[ -x "${candidate}" ]]; then QSB="${candidate}"; break; fi
    done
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
AYOMONITOR_PACKAGED_SHADER="${SHADER_DIR}/carbon.frag.qsb" \
    "${PYINSTALLER}" --noconfirm "${ROOT_DIR}/AyoMonitor.spec"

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
