#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
mkdir -p .cache results
for name in volcano koordinator; do
 case $name in
 volcano) sha=cc8dae7568d7919ac5b22ef70ffc800ed3ad042d; repo=volcano-sh/volcano;;
 koordinator) sha=fe2f219647fbf82a99609b4f3645d4af9820e9f2; repo=koordinator-sh/koordinator;;
 esac
 src="${SOURCE_ROOT:-$root/.cache/git}/$name"
 if ! test -d "$src/.git";then
  [[ -z ${SOURCE_ROOT:-} ]] || exit 1
  git init -q "$src"
  git -C "$src" fetch --depth 1 https://github.com/"$repo".git "$sha"
 fi
 mkdir -p ".cache/$name"
 git init -q ".cache/$name"
 git -C "$src" archive "$sha" | tar -xf - -C ".cache/$name"
done
