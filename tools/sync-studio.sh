#!/usr/bin/env bash
# Copy RPC Studio, the browser tool, into this site (served at /studio/).
#
#   tools/sync-studio.sh [rpcortex-studio checkout]   default: ../rpcortex-studio, beside this repository
#
# The tool is web/ in the rpcortex-studio repository (it moved there from RPCortex-v2/tools/web
# so that changing it no longer needs a firmware release): a static Web Serial page. This replaces
# studio/ with a copy of it, whole, so a file removed there is removed here too, and writes
# studio/SOURCE.json naming the commit it came from (tool.html shows it). Tests, notes and
# version-control files are left out. Then rebuild, look at the tool page and studio/, and commit
# studio/ on its own:
#
#   python3 site/build.py && python3 site/build.py --check
#   git add studio && git commit -m "Tool: <what changed>"
set -euo pipefail

site="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
repo="${1:-$site/../rpcortex-studio}"
src="$repo/web"
dest="$site/studio"

if [ ! -d "$src" ]; then
  echo "No web/ in $repo. Pass the path of an rpcortex-studio checkout." >&2
  exit 1
fi
if [ ! -f "$src/index.html" ]; then
  echo "$src has no index.html, so there is no page to publish yet." >&2
  exit 1
fi

commit="$(git -C "$repo" rev-parse HEAD 2>/dev/null || echo unknown)"
date="$(git -C "$repo" log -1 --format=%cs 2>/dev/null || echo "")"
dirty=false
if [ -n "$(git -C "$repo" status --porcelain -- web 2>/dev/null)" ]; then
  dirty=true
  echo "Note: web/ has uncommitted changes; the copy includes them and SOURCE.json says so." >&2
fi

stage="$site/.studio.new"
rm -rf "$stage"
trap 'rm -rf "$stage"' EXIT
mkdir -p "$stage"
( cd "$src" && tar -cf - \
    --exclude='.git' --exclude='.gitignore' --exclude='CLAUDE*' --exclude='AGENTS*' \
    --exclude='__pycache__' --exclude='*.pyc' --exclude='node_modules' --exclude='.DS_Store' \
    --exclude='./test' --exclude='./tests' . ) | ( cd "$stage" && tar -xf - )

cat > "$stage/SOURCE.json" <<JSON
{
  "note": "Copied from web/ in the rpcortex-studio repository by tools/sync-studio.sh. Change it there, not here.",
  "commit": "$commit",
  "date": "$date",
  "dirty": $dirty
}
JSON

rm -rf "$dest"
mv "$stage" "$dest"
trap - EXIT

count="$(find "$dest" -type f | wc -l | tr -d ' ')"
echo "studio/: $count files from ${commit:0:8}${date:+ ($date)}$([ "$dirty" = true ] && echo ', with uncommitted changes')"
echo "Next: python3 site/build.py && python3 site/build.py --check, look at the tool page, then commit studio/."
