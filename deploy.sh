#!/usr/bin/env bash
# Build the site and publish docs/ to the gh-pages branch.
#
# GitHub Pages for muk9292/tessera-tools is served from the gh-pages branch
# (root). The Pickle GitHub app cannot call the Pages settings API, and a
# gh-pages branch is what enables/serves Pages for this project site.
# main holds the sources; every publish copies the fresh docs/ into gh-pages.
set -euo pipefail
cd "$(dirname "$0")"

python3 build.py

tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -a docs/. "$tmp/"
cd "$tmp"
git init -q -b gh-pages
git add -A
git -c user.name="muk9292" -c user.email="muk9292@users.noreply.github.com" \
    commit -q -m "Publish site $(date -u +%Y-%m-%dT%H:%MZ)"
git push -q -f "https://github.com/muk9292/tessera-tools.git" gh-pages
echo "published docs/ to gh-pages -> https://muk9292.github.io/tessera-tools/"
