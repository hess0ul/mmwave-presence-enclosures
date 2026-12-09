#!/bin/sh
# Copy rendered PNGs into docs/img: <guide>_<name>.png -> docs/img/<folder>/<name>.png,
# ld2410c_* / ld2450_* / xiao_* / s2mini_* -> docs/img/common/.
# usage: tools/guide/publish.sh <png dir> <guide prefix> <docs folder>
set -e
src=$1; prefix=$2; folder=$3
root=$(dirname "$0")/../..
mkdir -p "$root/docs/img/$folder" "$root/docs/img/common"
for f in "$src"/*.png; do
  b=$(basename "$f")
  case "$b" in
    ld2410c_*|ld2450_*|xiao_*|s2mini_*|n2420_*) cp "$f" "$root/docs/img/common/$b" ;;
    "${prefix}"_*) cp "$f" "$root/docs/img/$folder/${b#${prefix}_}" ;;
  esac
done
