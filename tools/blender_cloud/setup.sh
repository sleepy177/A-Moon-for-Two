#!/usr/bin/env bash
set -euo pipefail

BLENDER_VERSION="${BLENDER_VERSION:-4.3.2}"
BLENDER_SERIES="Blender4.3"
INSTALL_ROOT="${HOME}/.local/opt"
BLENDER_DIR="${INSTALL_ROOT}/blender-${BLENDER_VERSION}"
ARCHIVE="blender-${BLENDER_VERSION}-linux-x64.tar.xz"
BASE_URL="https://download.blender.org/release/${BLENDER_SERIES}"

if [[ "$(uname -m)" != "x86_64" ]]; then
  echo "ERROR: This setup currently supports x86_64 Linux only." >&2
  exit 2
fi

mkdir -p "${INSTALL_ROOT}" "${HOME}/.local/bin"
if [[ ! -x "${BLENDER_DIR}/blender" ]]; then
  tmp="$(mktemp -d)"
  trap 'rm -rf "$tmp"' EXIT
  curl --fail --location --retry 4 --retry-delay 2 "${BASE_URL}/${ARCHIVE}" -o "${tmp}/${ARCHIVE}"
  curl --fail --location --retry 4 --retry-delay 2 "${BASE_URL}/blender-${BLENDER_VERSION}.sha256" -o "${tmp}/checksums.txt"
  grep " ${ARCHIVE}$" "${tmp}/checksums.txt" > "${tmp}/selected.sha256"
  (cd "${tmp}" && sha256sum --check selected.sha256)
  mkdir -p "${BLENDER_DIR}"
  tar -xJf "${tmp}/${ARCHIVE}" -C "${BLENDER_DIR}" --strip-components=1
fi

ln -sfn "${BLENDER_DIR}/blender" "${HOME}/.local/bin/blender"
echo "${HOME}/.local/bin" >> "${GITHUB_PATH:-/dev/null}" 2>/dev/null || true
export PATH="${HOME}/.local/bin:${PATH}"

blender --version
blender --background --factory-startup --python-expr 'import bpy,bmesh; print("BLENDER_RUNTIME_OK", bpy.app.version_string, "bpy", hasattr(bpy,"ops"), "bmesh", hasattr(bmesh,"new"))'
