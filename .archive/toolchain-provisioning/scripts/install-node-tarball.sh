#!/usr/bin/env bash
# Install the latest release of a Node MAJOR under ~/.local and link it into
# ~/.local/bin. Verifies the vendor checksum before extracting.
#
# Usage: install-node-tarball.sh <major> [lts]
#   install-node-tarball.sh 24        latest 24.x, LTS or not
#   install-node-tarball.sh 24 lts    newest LTS line of that major
set -euo pipefail

major="${1:?usage: install-node-tarball.sh <major> [lts]}"
lts_only="${2:-}"
case "$major" in ''|*[!0-9]*) echo "major must be numeric, got: $major" >&2; exit 2;; esac

os="$(uname -s | tr '[:upper:]' '[:lower:]')"
arch="$(uname -m)"
case "$os-$arch" in
  linux-x86_64)              plat=linux-x64 ;;
  linux-aarch64|linux-arm64) plat=linux-arm64 ;;
  darwin-x86_64)             plat=darwin-x64 ;;
  darwin-arm64)              plat=darwin-arm64 ;;
  *) echo "unsupported platform: $os-$arch" >&2; exit 2 ;;
esac

tmp="$(mktemp -d)"
trap 'rm -rf "$tmp"' EXIT
curl -fsSL https://nodejs.org/dist/index.json -o "$tmp/index.json"

ver="$(python3 - "$tmp/index.json" "$major" "$lts_only" <<'PY'
import json, sys
rows = json.load(open(sys.argv[1]))
major, lts_only = sys.argv[2], sys.argv[3]
cand = [r["version"] for r in rows
        if r["version"].startswith("v%s." % major) and (not lts_only or r.get("lts"))]
if not cand:
    sys.exit("no Node %s release found" % major)
print(max(cand, key=lambda v: tuple(int(x) for x in v[1:].split("."))))
PY
)"

pkg="node-$ver-$plat"
echo "installing $ver ($plat) from nodejs.org"
curl -fsSL "https://nodejs.org/dist/$ver/$pkg.tar.xz" -o "$tmp/$pkg.tar.xz"
curl -fsSL "https://nodejs.org/dist/$ver/SHASUMS256.txt" -o "$tmp/SHASUMS256.txt"

if command -v sha256sum >/dev/null 2>&1; then check="sha256sum -c -"; else check="shasum -a 256 -c -"; fi
( cd "$tmp" && awk -v f="$pkg.tar.xz" '$2 == f' SHASUMS256.txt | $check )

mkdir -p "$HOME/.local/opt" "$HOME/.local/bin"
rm -rf "$HOME/.local/opt/$pkg"
tar -xJf "$tmp/$pkg.tar.xz" -C "$HOME/.local/opt"

for b in node npm npx corepack; do
  [ -x "$HOME/.local/opt/$pkg/bin/$b" ] || continue
  ln -sfn "$HOME/.local/opt/$pkg/bin/$b" "$HOME/.local/bin/$b"
done
hash -r 2>/dev/null || true

echo "installed $ver -> $HOME/.local/opt/$pkg"
echo "node on PATH now: $(command -v node) ($(node --version))"
