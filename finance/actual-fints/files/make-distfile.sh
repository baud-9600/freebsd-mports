#!/bin/sh
#
# Rebuilds the distfile that carries the sources plus node_modules.
#
# It runs outside the port build because two things it needs are missing in
# the build jails: network for npm and a C compiler for better-sqlite3. Run it
# on a machine that has node 24, npm and a C++ toolchain, then upload the
# tarball and update distinfo.

set -eu

version="${1:-0.1.0}"
here=$(dirname "$0")
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT

mkdir -p "$work/actual-fints-$version"
cp -R "$here/package.json" "$here/package-lock.json" "$here/src" "$here/test" "$here/LICENSE" \
	"$work/actual-fints-$version/"

cd "$work/actual-fints-$version"
npm ci --omit=dev --dangerously-allow-all-scripts

cd "$work"
tar czf "actual-fints-$version.tar.gz" "actual-fints-$version"
echo "built $work/actual-fints-$version.tar.gz"
echo "size and checksum for distinfo:"
SIZE=$(stat -f%z "actual-fints-$version.tar.gz" 2>/dev/null || stat -c%s "actual-fints-$version.tar.gz")
echo "SIZE (actual-fints-$version.tar.gz) = $SIZE"
shasum -a 256 "actual-fints-$version.tar.gz" 2>/dev/null || sha256sum "actual-fints-$version.tar.gz"
