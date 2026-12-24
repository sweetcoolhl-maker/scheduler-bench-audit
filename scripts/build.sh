#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
root=$PWD
export CGO_ENABLED=0 GOWORK=off GOMAXPROCS=4
for project in volcano koordinator;do
 if [[ $project == volcano ]];then pkg=./pkg/scheduler/actions/allocate; variant=clone; else pkg=./pkg/scheduler/plugins/nodenumaresource; variant=intersection;fi
 cd "$root/.cache/$project"
 go test -c -o "$root/.cache/$project.base" "$pkg"
 [[ $(git apply --numstat "$root/patches/$variant.patch" | wc -l) -eq 1 ]]
 git apply --check "$root/patches/$variant.patch"
 git apply "$root/patches/$variant.patch"
 trap 'git apply -R "$root/patches/$variant.patch"' EXIT
 go test -c -o "$root/.cache/$project.patch" "$pkg"
 git apply -R "$root/patches/$variant.patch"
 trap - EXIT
 if cmp -s "$root/.cache/$project.base" "$root/.cache/$project.patch";then echo 'Identical binaries, refusing comparison' >&2; exit 1;fi
done
