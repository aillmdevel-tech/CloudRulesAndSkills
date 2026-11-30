#!/usr/bin/env bash
# Reference media (other people's promo videos, covers, Roblox key frames, transcripts) <-> PRIVATE repo GameFactoryMedia.
#   scripts/media_sync.sh push   # this machine -> repo (one commit per batch, then git push)
#   scripts/media_sync.sh pull   # repo -> this machine (adds/updates files, deletes nothing)
# Analysis only: the media repo must stay private; push refuses otherwise. Per-game references/ are not included.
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
  if find "$M" -path "$M/.git" -prune -o -type f -size +95M -print | grep .; then echo "ABORT: files above GitHub's 100 MB limit"; exit 1; fi
  for p in "$M"/RobloxLibrary "$M"/PromoLibrary/* "$M"; do
    git -C "$M" add -A -- "$p"
    git -C "$M" diff --cached --quiet || { git -C "$M" commit -q -m "media: $(basename "$p")"; g push -q -u origin HEAD:main; echo "pushed $(basename "$p")"; }
  done ;;
pull)
  g pull -q --ff-only origin main
  mkdir -p "$GAMES/PromoLibrary" "$GF/RobloxLibrary"
  rsync -a --update "$M/PromoLibrary/" "$GAMES/PromoLibrary/"
  rsync -a --update "$M/RobloxLibrary/" "$GF/RobloxLibrary/"
  echo "media -> $GAMES/PromoLibrary, $GF/RobloxLibrary" ;;
*) echo "usage: media_sync.sh push|pull"; exit 1 ;;
esac
