#!/bin/sh
# Standalone installer for refgraph (macOS & Linux).
# Usage:
#   curl -LsSf https://github.com/LostDocument/refgraph/releases/latest/download/install.sh | sh
# Optional env vars:
#   REFGRAPH_VERSION      Release tag (e.g. v0.1.0) or "latest" (default: latest)
#   REFGRAPH_INSTALL_DIR  Destination bin directory (default: $HOME/.local/bin)

set -eu

REPO="LostDocument/refgraph"
VERSION="${REFGRAPH_VERSION:-latest}"
INSTALL_DIR="${REFGRAPH_INSTALL_DIR:-$HOME/.local/bin}"

need_cmd() {
    if ! command -v "$1" >/dev/null 2>&1; then
        echo "Error: required command '$1' not found." >&2
        exit 1
    fi
}

need_cmd curl
need_cmd tar

OS="$(uname -s)"
ARCH="$(uname -m)"

case "$OS" in
    Linux)
        case "$ARCH" in
            x86_64|amd64) TARGET="x86_64-unknown-linux-gnu" ;;
            *)
                echo "Error: unsupported Linux architecture: $ARCH" >&2
                exit 1
                ;;
        esac
        ;;
    Darwin)
        case "$ARCH" in
            arm64|aarch64) TARGET="aarch64-apple-darwin" ;;
            x86_64) TARGET="x86_64-apple-darwin" ;;
            *)
                echo "Error: unsupported macOS architecture: $ARCH" >&2
                exit 1
                ;;
        esac
        ;;
    *)
        echo "Error: unsupported OS: $OS" >&2
        exit 1
        ;;
esac

ARCHIVE="refgraph-${TARGET}.tar.gz"
if [ "$VERSION" = "latest" ]; then
    BASE_URL="https://github.com/${REPO}/releases/latest/download"
else
    BASE_URL="https://github.com/${REPO}/releases/download/${VERSION}"
fi

TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT INT TERM

echo "Downloading ${ARCHIVE} (${VERSION})..."
curl -fsSL "${BASE_URL}/${ARCHIVE}" -o "${TMP_DIR}/${ARCHIVE}"
curl -fsSL "${BASE_URL}/SHA256SUMS.txt" -o "${TMP_DIR}/SHA256SUMS.txt"

EXPECTED_HASH="$(grep "[[:space:]]${ARCHIVE}\$" "${TMP_DIR}/SHA256SUMS.txt" | awk '{print $1}' | head -n 1)"
if [ -z "$EXPECTED_HASH" ]; then
    echo "Error: ${ARCHIVE} not found in SHA256SUMS.txt" >&2
    exit 1
fi

if command -v sha256sum >/dev/null 2>&1; then
    ACTUAL_HASH="$(sha256sum "${TMP_DIR}/${ARCHIVE}" | awk '{print $1}')"
elif command -v shasum >/dev/null 2>&1; then
    ACTUAL_HASH="$(shasum -a 256 "${TMP_DIR}/${ARCHIVE}" | awk '{print $1}')"
else
    echo "Error: neither sha256sum nor shasum found." >&2
    exit 1
fi

if [ "$ACTUAL_HASH" != "$EXPECTED_HASH" ]; then
    echo "Error: SHA-256 mismatch for ${ARCHIVE} (expected ${EXPECTED_HASH}, got ${ACTUAL_HASH})" >&2
    exit 1
fi

tar -xzf "${TMP_DIR}/${ARCHIVE}" -C "${TMP_DIR}"
mkdir -p "$INSTALL_DIR"
install -m 755 "${TMP_DIR}/refgraph" "${INSTALL_DIR}/refgraph"

echo "Installed refgraph to ${INSTALL_DIR}/refgraph"
case ":$PATH:" in
    *":${INSTALL_DIR}:"*) ;;
    *)
        echo "Note: add ${INSTALL_DIR} to your PATH to run 'refgraph' directly."
        ;;
esac
