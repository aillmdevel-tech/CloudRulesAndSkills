#!/usr/bin/env bash
# Reference media (other people's promo videos, covers, Roblox key frames, transcripts, storyboard sheets) <-> PRIVATE repo GameFactoryMedia.
#   scripts/media_sync.sh push   # this machine -> repo (one commit per batch, then git push)
#   scripts/media_sync.sh pull   # repo -> this machine (adds/updates files, deletes nothing)
# Analysis only: the media repo must stay private; push refuses otherwise. From per-game references/ only storyboard sheets are included.
set -euo pipefail
OWNER="aillmdevel-tech"; NAME="GameFactoryMedia"
C="$HOME/.claude/CLAUDE.md"
GF="$(sed -n 's/^- GameFactory[^`]*`\(.*\)`.*/\1/p' "$C" | head -1)"
GAMES="$(sed -n 's/^- Папка игр: `\(.*\)`.*/\1/p' "$C" | head -1)"
[ -n "$GF" ] && [ -n "$GAMES" ] || { echo "GameFactory / games paths not found in $C"; exit 1; }
M="$(cd "$(dirname "$0")/../.." && pwd)/$NAME"
export GH_TOKEN="$(gh auth token --user "$OWNER")"
if [ ! -d "$M/.git" ]; then
  gh repo clone "$OWNER/$NAME" "$M"
  git -C "$M" config user.name "$OWNER"; git -C "$M" config user.email "$(gh api user --jq '"\(.id)+\(.login)@users.noreply.github.com"')"
fi
g() { git -C "$M" -c credential.helper= -c credential.helper='!f() { test "$1" = get && echo username='"$OWNER"' && echo "password=$GH_TOKEN"; }; f' "$@"; }
case "${1:-}" in
push)
  [ "$(gh repo view "$OWNER/$NAME" --json visibility --jq .visibility)" = PRIVATE ] || { echo "ABORT: $NAME is not private"; exit 1; }
  mkdir -p "$M/PromoLibrary" "$M/RobloxLibrary"
  rsync -a --exclude .DS_Store "$GAMES/PromoLibrary/" "$M/PromoLibrary/"
  for d in refs media transcripts; do [ -d "$GF/RobloxLibrary/$d" ] && rsync -a --exclude .DS_Store "$GF/RobloxLibrary/$d/" "$M/RobloxLibrary/$d/"; done
  mkdir -p "$M/ReferenceNotes"; "$HOME/.local/bin/resource-run" python3 "$GF/tools/collect_refs.py" --boards "$M/ReferenceNotes"
  if find "$M" -path "$M/.git" -prune -o -type f -size +95M -print | grep .; then echo "ABORT: files above GitHub's 100 MB limit"; exit 1; fi
  # small packs: one big push dies with HTTP 408 on a slow uplink. --no-thin + window 0: media does not delta.
  export GIT_LITERAL_PATHSPECS=1; g config http.postBuffer 104857600; g config pack.window 0; g config gc.auto 0; g config diff.renames false
  git -C "$M" rev-parse -q --verify HEAD >/dev/null && g push -q --no-thin -u origin HEAD:main
  while :; do
    # next ~30 MB of new/changed/deleted files
    git -C "$M" ls-files -z -o -m -d --exclude-standard | python3 -c '
import os,sys
root,size,seen=sys.argv[1],0,set()
for f in sys.stdin.buffer.read().split(b"\0"):
    if not f or f in seen: continue
    p=os.path.join(os.fsencode(root),f); s=os.path.getsize(p) if os.path.exists(p) else 0
    if seen and size+s>30e6: break
    seen.add(f); size+=s
sys.stdout.buffer.write(b"\0".join(sorted(seen)))' "$M" > "$M/.git/batch"
    [ -s "$M/.git/batch" ] || break
    git -C "$M" add -A --pathspec-from-file="$M/.git/batch" --pathspec-file-nul
    git -C "$M" diff --cached --quiet && break
    git -C "$M" commit -q -m "media batch"
    n=0; until g push -q --no-thin -u origin HEAD:main; do n=$((n+1)); [ $n -ge 4 ] && { echo "ABORT: push failed, re-run to resume"; exit 1; }; sleep 10; done
    echo "pushed batch, $(git -C "$M" ls-files | wc -l | tr -d ' ') files"
    [ -z "${AFTER_BATCH:-}" ] || eval "$AFTER_BATCH"
  done ;;
pull)
  g pull -q --ff-only origin main
  mkdir -p "$GAMES/PromoLibrary" "$GF/RobloxLibrary"
  rsync -a --update "$M/PromoLibrary/" "$GAMES/PromoLibrary/"
  rsync -a --update "$M/RobloxLibrary/" "$GF/RobloxLibrary/"
  if [ -d "$M/ReferenceNotes" ]; then mkdir -p "$GF/ReferenceNotes"; rsync -a --update "$M/ReferenceNotes/" "$GF/ReferenceNotes/"; fi
  echo "media -> $GAMES/PromoLibrary, $GF/RobloxLibrary, $GF/ReferenceNotes" ;;
*) echo "usage: media_sync.sh push|pull"; exit 1 ;;
esac
