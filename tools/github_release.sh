#!/usr/bin/env bash
# Create a draft GitHub release with everything needed to run Christmas After Dark on a C64U:
# sidnoel.prg, sidnoel.reu, sidnoel.cfg, README.md, SHA256SUMS and the zip of the folder.
#
# Usage: tools/github_release.sh VERSION [SCENE.reu [SCENE.prg]]
#   VERSION  X.Y.Z, or X.Y.Z-rcN / X.Y.Z-betaN for a pre-release (same tag scheme as c64stream).
#            Default files: build/final/scene.reu and build/final/scene.prg.
#   RELEASE_STATUS  optional sentence for the notes of a pre-release (default: not yet proven on hardware).
#
# The release is always created as a draft, so it is visible only to repository collaborators and
# no tag is pushed until someone publishes it on GitHub. rc and beta versions are also marked as
# pre-releases. Publishing is left to the user after the hardware verification has passed.
set -euo pipefail
root=$(cd -- "$(dirname -- "$0")/.." && pwd)
cd "$root"
version=${1:?usage: $0 VERSION [SCENE.reu [SCENE.prg]]}
reu=${2:-build/final/scene.reu}
prg=${3:-build/final/scene.prg}

if [[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]]; then
    prerelease=()
elif [[ $version =~ ^[0-9]+\.[0-9]+\.[0-9]+-(beta|rc)[0-9]+$ ]]; then
    prerelease=(--prerelease)
else
    echo "version must be X.Y.Z or X.Y.Z-rcN / X.Y.Z-betaN, not '$version'" >&2
    exit 2
fi
if gh release view "$version" >/dev/null 2>&1; then
    echo "release $version exists already" >&2
    exit 1
fi
if [ -n "$(git status --porcelain --untracked-files=no)" ]; then
    echo "working tree has uncommitted changes; commit them first" >&2
    exit 1
fi
git fetch -q origin main
head=$(git rev-parse HEAD)
if ! git merge-base --is-ancestor "$head" origin/main; then
    echo "HEAD $head is not on origin/main; push it first" >&2
    exit 1
fi

out=dist/$version
tools/package_release.sh "$reu" "$prg" "$out"
stage=$out/sid-noel
zip=$out/christmas-after-dark.zip    # unversioned name: the README links to releases/latest/download

notes=$out/NOTES.md
{
    echo "Christmas After Dark $version"
    echo
    if [ ${#prerelease[@]} -gt 0 ]; then
        echo "Release candidate. ${RELEASE_STATUS:-Not yet proven by the full-length recording on the C64 Ultimate.}"
        echo
    fi
    echo "Copy the folder sid-noel (sidnoel.prg, sidnoel.reu, sidnoel.cfg) to a USB stick or SD card and run"
    echo "sidnoel.prg on a C64 Ultimate. Settings and requirements are in README.md. The zip holds the same folder."
    echo
    echo "Source commit: $head"
    echo
    echo '```'
    cat "$stage/SHA256SUMS"
    (cd "$out" && sha256sum "$(basename "$zip")")
    echo '```'
} > "$notes"

gh release create "$version" --draft "${prerelease[@]}" --target "$head" \
    --title "Christmas After Dark $version" --notes-file "$notes" \
    "$stage/sidnoel.prg" "$stage/sidnoel.reu" "$stage/sidnoel.cfg" "$stage/README.md" "$stage/SHA256SUMS" "$zip"
