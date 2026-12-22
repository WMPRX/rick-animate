#!/usr/bin/env bash
# NoCodeHack animation engine - macOS / Linux installer.  Run from the repo folder:  bash install.sh
set -e
root="$(cd "$(dirname "$0")" && pwd)"
cd "$root"

py=""
for c in python3 python; do
  if command -v "$c" >/dev/null && "$c" -c 'import sys;sys.exit(0 if sys.version_info>=(3,10) else 1)'; then py="$c"; break; fi
done
if [ -z "$py" ]; then
  echo 'FAIL  Python 3.10 or newer not found (macOS: brew install python, Ubuntu: sudo apt install python3 python3-venv)'; exit 1
fi
echo "OK    Python: $py"

[ -x .venv/bin/python ] || "$py" -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check -q --upgrade pip
.venv/bin/python -m pip install --disable-pip-version-check -q -r requirements.txt
echo 'OK    packages installed in .venv'

[ -f .env ] || cp .env.example .env

skill_home="${ANIMATION_SKILL_HOME:-$HOME}"
claude_home="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
if [ -n "$ANIMATION_SKILL_HOME" ]; then claude_home="$skill_home/.claude"; fi
for base in "$claude_home/skills" "$skill_home/.agents/skills"; do
  dst="$base/mak-animate"
  mkdir -p "$dst"
  [ "$skill_home" = "$root" ] && continue
  cp .claude/skills/mak-animate/SKILL.md "$dst/"
  printf '%s\n%s\n' "$root" "$root/.venv/bin/python" > "$dst/engine-root.txt"
  echo "OK    skill registered: $dst"
  old="$base/animation-engine"                       # former name: retire the copy this folder installed
  if [ -f "$old/engine-root.txt" ] && [ "$(head -n 1 "$old/engine-root.txt")" = "$root" ]; then
    keep="$root/.cache/old-skill/$(basename "$(dirname "$base")")"
    mkdir -p "$keep"
    mv -f "$old/SKILL.md" "$old/engine-root.txt" "$keep/" && rmdir "$old" 2>/dev/null || true
    echo "OK    old name animation-engine retired, copy kept in $keep"
  fi
done

set +e
.venv/bin/python -m engine doctor
code=$?
echo
echo 'Next: in Claude Code type /mak-animate   |   in Codex say: use the mak-animate skill'
exit $code
