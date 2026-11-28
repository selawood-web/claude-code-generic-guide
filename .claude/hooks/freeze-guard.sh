#!/usr/bin/env bash
# Hook: freeze-guard (UserPromptExpansion for /freeze and /unfreeze; PreToolUse on
#       Edit|Write|MultiEdit|NotebookEdit)
# Registered by: .claude/settings.json, two entries.
# Purpose: hold one session's file edits inside one directory (F004,
#          features/F004-directory-freeze.md; design in
#          decisions/2026-11-27-f004-freeze-architecture.md).
#
# UserPromptExpansion fires only when the owner types a command, so only the owner
# can freeze or unfreeze: Claude invoking the skill itself is blocked by
# disable-model-invocation, and nothing Claude can call reaches this branch.
#   /freeze <dir>  resolve <dir> against the project root; it must be an existing
#                  directory inside the project and not the root itself. State goes
#                  to a per-session file beside the other guards' state.
#   /freeze        report what is frozen.
#   /unfreeze      remove the state.
# Plain stdout here is added to Claude's context; exit 2 stops the command from
# expanding and shows stderr to the owner, which is how a bad directory is refused.
#
# PreToolUse: with no state file for this session it exits 0 having forked nothing.
# Otherwise it resolves the target (file_path, or notebook_path for NotebookEdit),
# with one realpath call, and exits 2 when it lies outside the frozen directory;
# the product hands stderr to Claude as the reason. A path it cannot read while a
# freeze is active is refused too: the guard fails loudly, never open.
#
# Not a security boundary (F004 non-goal): Bash can still write anywhere.
# CCGG_FREEZE_GUARD=off disables it entirely.
set -uo pipefail

[ "${CCGG_FREEZE_GUARD:-}" = "off" ] && exit 0

IFS= read -r -d '' INPUT || true

# Raw (still JSON-escaped) value of the first top-level-looking string key.
# Escaped quotes inside a JSON string cannot start a match: "key" must be followed
# by a colon, and inside a string that colon is preceded by \".
json_raw() {
  local re="\"$1\"[[:space:]]*:[[:space:]]*\"(([^\"\\\\]|\\\\.)*)\""
  if [[ $INPUT =~ $re ]]; then REPLY="${BASH_REMATCH[1]}"; return 0; fi
  REPLY=""; return 1
}

# JSON string unescape for the two escapes a path carries; anything else (\u, \n)
# fails, and the caller refuses rather than guess.
json_unescape() {
  local v="$1"
  v="${v//\\\\/$'\x01'}"
  v="${v//\\\"/\"}"
  v="${v//\\\//\/}"
  [[ $v == *\\* ]] && return 1
  REPLY="${v//$'\x01'/\\}"
}

# A path in one form: forward slashes, a Windows drive as /c, relative paths
# anchored at the project root. No forks.
to_posix() {
  local p="${1//\\//}"
  if [[ $p =~ ^([A-Za-z]):(/.*)?$ ]]; then
    local drive="${BASH_REMATCH[1]}"
    p="/${drive,,}${BASH_REMATCH[2]}"
  fi
  [[ $p == /* ]] || p="$ROOT/$p"
  REPLY="$p"
}

# Resolve .. and symlinks; -m accepts a file that does not exist yet.
resolve() {
  REPLY="$(realpath -m -- "$1" 2>/dev/null)" && [ -n "$REPLY" ]
}

# Windows file systems ignore case; compare in one case there.
fold() {
  case "${OSTYPE:-}" in msys*|cygwin*|win*) REPLY="${1,,}" ;; *) REPLY="$1" ;; esac
}

inside() { # $1 = resolved path, $2 = resolved directory
  fold "$1"; local p="$REPLY"; fold "$2"; local d="$REPLY"
  [[ $p == "$d" || $p == "$d"/* ]]
}

json_raw session_id; session="${REPLY//[^A-Za-z0-9-]/}"
[ -n "$session" ] || exit 0
json_raw hook_event_name; event="$REPLY"

state="${TMPDIR:-/tmp}/ccgg-context-guard-${UID:-user}"
freeze="$state/$session.freeze"

# --- PreToolUse: the fast path first ---------------------------------------------
if [ "$event" = "PreToolUse" ]; then
  [ -f "$freeze" ] || exit 0
  dir=""; shown=""
  { read -r dir; read -r shown; } < "$freeze" 2>/dev/null || true
  [ -n "$dir" ] || exit 0
  to_posix "${CLAUDE_PROJECT_DIR:-.}"; ROOT="$REPLY"
  raw=""
  json_raw file_path || json_raw notebook_path || true
  raw="$REPLY"
  if [ -z "$raw" ] || ! json_unescape "$raw"; then
    echo "Freeze guard: this session is frozen to $shown, and this call's target path could not be read, so it was refused. Use a plain path inside $shown, or ask the owner to run /unfreeze." >&2
    exit 2
  fi
  to_posix "$REPLY"
  if ! resolve "$REPLY"; then
    echo "Freeze guard: this session is frozen to $shown, and the target path could not be resolved (realpath -m failed), so the call was refused. Ask the owner to run /unfreeze if this persists." >&2
    exit 2
  fi
  target="$REPLY"
  inside "$target" "$dir" && exit 0
  rel="$target"; inside "$target" "$ROOT" && rel="${target:${#ROOT}+1}"
  echo "Freeze guard: this session is frozen to $shown, and $rel is outside it, so this edit was refused before the file changed. Keep the change inside $shown, or stop and ask the owner to run /unfreeze; do not write the file another way." >&2
  exit 2
fi

# --- UserPromptExpansion: /freeze and /unfreeze ------------------------------------
[ "$event" = "UserPromptExpansion" ] || exit 0
json_raw command_name; name="$REPLY"
case "$name" in freeze|unfreeze) ;; *) exit 0 ;; esac

current=""
[ -f "$freeze" ] && { { read -r _; read -r current; } < "$freeze" 2>/dev/null || true; }

if [ "$name" = "unfreeze" ]; then
  if [ -n "$current" ]; then
    rm -f "$freeze"
    echo "freeze-guard: unfrozen. Edits were held to $current until now; the whole project is editable again."
  else
    echo "freeze-guard: nothing was frozen in this session; nothing changed."
  fi
  exit 0
fi

json_raw command_args; args="$REPLY"
json_unescape "$args" && args="$REPLY"
args="${args#"${args%%[![:space:]]*}"}"; args="${args%"${args##*[![:space:]]}"}"
case "$args" in \"*\") args="${args:1:${#args}-2}" ;; \'*\') args="${args:1:${#args}-2}" ;; esac

if [ -z "$args" ]; then
  if [ -n "$current" ]; then
    echo "freeze-guard: this session is frozen to $current. Edits by Edit, Write and NotebookEdit outside it are refused; Bash is not guarded. /unfreeze lifts it."
  else
    echo "freeze-guard: nothing is frozen in this session. /freeze <dir> holds edits inside one directory."
  fi
  exit 0
fi

to_posix "${CLAUDE_PROJECT_DIR:-.}"
resolve "$REPLY" || { echo "freeze-guard: the project root could not be resolved, so nothing was frozen." >&2; exit 2; }
ROOT="$REPLY"
to_posix "$args"
if ! resolve "$REPLY"; then
  echo "freeze-guard: '$args' could not be resolved, so nothing was frozen." >&2; exit 2
fi
dir="$REPLY"
if ! inside "$dir" "$ROOT"; then
  echo "freeze-guard: '$args' is outside this project, so nothing was frozen. Give a directory inside the project." >&2; exit 2
fi
fold "$dir"; a="$REPLY"; fold "$ROOT"
if [ "$a" = "$REPLY" ]; then
  echo "freeze-guard: '$args' is the whole project, which would freeze nothing. Give one directory inside it." >&2; exit 2
fi
if [ ! -d "$dir" ]; then
  echo "freeze-guard: '$args' is not an existing directory, so nothing was frozen." >&2; exit 2
fi

shown="${dir:${#ROOT}+1}"
mkdir -p "$state" 2>/dev/null && printf '%s\n%s\n' "$dir" "$shown" > "$freeze" 2>/dev/null || {
  echo "freeze-guard: the freeze could not be saved to $state, so nothing was frozen." >&2; exit 2; }
if [ -n "$current" ] && [ "$current" != "$shown" ]; then
  echo "freeze-guard: this session is now frozen to $shown (it was $current). Edits by Edit, Write and NotebookEdit outside it are refused; Bash is not guarded. /unfreeze lifts it."
else
  echo "freeze-guard: this session is now frozen to $shown. Edits by Edit, Write and NotebookEdit outside it are refused; Bash is not guarded. /unfreeze lifts it."
fi
exit 0
