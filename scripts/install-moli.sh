#!/usr/bin/env bash
# Pinned upstream release assets; preserve the bundled third-party notices.
set -euo pipefail
moli_arch=${1:?Expected amd64 or arm64}
moli_destination=${2:-/opt/moli}
case "$moli_arch" in
  amd64)
    moli_target=x86_64-unknown-linux-gnu
    moli_checksum=ed63ac9dcb83c8a0513fa6f3c5e0bf573eaf7e749555c8fe5dc42b9a48fa0203
    ;;
  arm64)
    moli_target=aarch64-unknown-linux-gnu
    moli_checksum=a5fba551a2085fab6d5e509ed514934047f28893843574c247399f383b0bf27e
    ;;
  *) echo "Unsupported Moli architecture: $moli_arch" >&2; exit 1 ;;
esac
moli_tmp=$(mktemp -d)
trap 'rm -rf "$moli_tmp"' EXIT
curl --proto '=https' --tlsv1.2 -fsSL --retry 3 --max-time 180 \
  "https://github.com/lexmount/moli/releases/download/v1.1.37/moli-${moli_target}.tar.gz" \
  -o "$moli_tmp/moli.tar.gz"
printf '%s  %s\n' "$moli_checksum" "$moli_tmp/moli.tar.gz" | sha256sum -c -
mkdir -p "$moli_destination"
tar -xzf "$moli_tmp/moli.tar.gz" -C "$moli_destination" --strip-components=1
test -f "$moli_destination/moli"
chmod 755 "$moli_destination/moli"
"$moli_destination/moli" --version
