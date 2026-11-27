#!/usr/bin/env bash
# Hook: freeze-canary (UserPromptSubmit, UserPromptExpansion, PreToolUse on file
#       writers, Stop) — TEMPORARY, F004 build step 1.
# Registered by: .claude/settings.json, four entries.
# Purpose: measure the four hook behaviours the F004 architecture record lists as
#          unverified (decisions/2026-11-27-f004-freeze-architecture.md). Silent
#          until a prompt in a session mentions /freeze; from then on it appends
#          that session's raw hook input to .claude/freeze-canary/canary.log and,
#          on Stop, prints a systemMessage to test whether the owner sees it.
#          Changes no behaviour: always exits 0. Removed when freeze-guard.sh lands.
set -uo pipefail
IFS= read -r -d '' INPUT || true
re='"session_id"[[:space:]]*:[[:space:]]*"([^"]*)"'
[[ $INPUT =~ $re ]] || exit 0
session="${BASH_REMATCH[1]//[^A-Za-z0-9-]/}"
re='"hook_event_name"[[:space:]]*:[[:space:]]*"([^"]*)"'
[[ $INPUT =~ $re ]] && event="${BASH_REMATCH[1]}" || event=""
dir="${CLAUDE_PROJECT_DIR:-.}/.claude/freeze-canary"
case "$event" in
  UserPromptSubmit|UserPromptExpansion)
    [[ $INPUT == *freeze* ]] && { mkdir -p "$dir" && : > "$dir/$session.on"; } ;;
esac
[ -f "$dir/$session.on" ] || exit 0
printf '%s\t%s\n' "$(date -u +%H:%M:%S)" "$INPUT" >> "$dir/canary.log"
if [ "$event" = "Stop" ]; then
  printf '%s\n' '{"systemMessage": "freeze-canary: if you can read this, a Stop hook systemMessage on exit 0 reaches the owner."}'
fi
exit 0
