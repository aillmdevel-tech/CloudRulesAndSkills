#!/bin/bash
# Daily scout snapshots (launchd com.gamefactory.scout). Steam wishlist + Steam released + Roblox + YouTube; ~1–3 min, no tokens.
GF="$(sed -n 's/^- GameFactory: `\(.*\)`.*/\1/p' "$HOME/.claude/CLAUDE.md" | head -1)"
S="$GF/DesignLibrary/scout/snapshots"; K="$(cd "$(dirname "$0")" && pwd)"
PY=/usr/local/bin/python3; [ -x "$PY" ] || PY=python3
RR="$HOME/.local/bin/resource-run"; [ -x "$RR" ] || RR=""
{
  echo "== $(date '+%F %T')"
  for i in $(seq 1 40); do
    $RR bash -c "$PY '$K/scout_steam.py' snapshot '$S/steam' --pages 4; $PY '$K/scout_steam.py' released '$S/steam-new' --pages 4; $PY '$K/scout_roblox.py' snapshot '$S/roblox'; $PY '$K/scout_youtube.py' '$S/youtube' --per 10 --detail 0 | tail -1"
    rc=$?; [ $rc -ne 75 ] && break; sleep 60
  done
  echo "rc=$rc"
  # Daily digest (no AI): growth over 7 days, saturation clusters, Steam fun risers. Read by game-idea-scout.
  D="$GF/DesignLibrary/scout/daily"; mkdir -p "$D"; F="$D/$(date +%F).md"
  for i in $(seq 1 40); do
    $RR bash -c "{ echo '# Scout digest $(date +%F)'; echo; echo '## Roblox: молодые игры, рост за 7 дней'; echo '\`\`\`'; $PY '$K/scout_roblox.py' report '$S/roblox' --max-age 60 --top 30 --days 7; echo '\`\`\`'; echo '## Roblox: ниши'; echo '\`\`\`'; $PY '$K/scout_roblox.py' niches '$S/roblox' --top 25; echo '\`\`\`'; echo '## Roblox: кластеры насыщения'; echo '\`\`\`'; $PY '$K/scout_roblox.py' clusters '$S/roblox'; echo '\`\`\`'; echo '## Steam: рост ранга (весёлые)'; echo '\`\`\`'; $PY '$K/scout_steam.py' risers '$S/steam' --fun --top 20; echo '\`\`\`'; echo '## Steam: вышедшие ≤ 90 д, онлайн сейчас (весёлые)'; echo '\`\`\`'; $PY '$K/scout_steam.py' hot '$S/steam-new' --top 25; echo '\`\`\`'; echo '## Steam: весёлые в топе вишлистов'; echo '\`\`\`'; $PY '$K/scout_steam.py' fun '$S/steam' --top 25; echo '\`\`\`'; } > '$F'"
    rc=$?; [ $rc -ne 75 ] && break; sleep 60
  done
  echo "digest rc=$rc → $F"
  # Roblox idea base (no AI): every 3 days numbers, diagnosis, inbox, signals, cleaning.
  for i in $(seq 1 40); do $RR $PY "$K/roblox_ideas.py" refresh --if-older 3; rc=$?; [ $rc -ne 75 ] && break; sleep 60; done
  echo "ideas rc=$rc"
  # Stock-simulator templates every 3 days, no AI.
  if [ -z "$(find "$S/templates" -name '*.json' -mtime -3 2>/dev/null)" ]; then for i in $(seq 1 40); do $RR $PY "$K/scout_templates.py" scan; rc=$?; [ $rc -ne 75 ] && break; sleep 60; done; echo "templates rc=$rc"; fi
  # Released Steam hits (monthly) and screen premises (weekly), no AI.
  if [ -z "$(find "$S/steam-hits.json" -mtime -30 2>/dev/null)" ]; then for i in $(seq 1 40); do $RR $PY "$K/scout_hits.py" collect; rc=$?; [ $rc -ne 75 ] && break; sleep 60; done; echo "hits rc=$rc"; fi
  SC="$GF/DesignLibrary/scout/daily/screen.md"
  if [ -z "$(find "$SC" -mtime -7 2>/dev/null)" ]; then
    for i in $(seq 1 40); do $RR bash -c "{ echo '# Screen $(date +%F)'; $PY '$K/scout_screen.py' netflix --top 40; $PY '$K/scout_screen.py' anime --top 30; $PY '$K/scout_screen.py' premieres --days 14; } > '$SC.tmp' && mv '$SC.tmp' '$SC'"; rc=$?; [ $rc -ne 75 ] && break; sleep 60; done; echo "screen rc=$rc"
  fi
} >> "$S/daily.log" 2>&1
