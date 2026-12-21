#!/usr/bin/env bash
# Block until a herdr terminal stops working, then print the final wait line.
#
# Usage: hc_wait_idle.sh <terminal> [max_minutes]   (default cap: 720 min)
#
# Why: `hc wait <t> --timeout 390` fits a 420 s tool call, so a long task costs one
# model wake-up per slice — 95 of them across one 11 h opencode turn (2026-12-15).
# Run THIS as a background terminal call with notify=true instead: one invocation,
# one notification on exit. The exit line is machine-parseable for the report:
#   hc_wait_idle: terminal t3 -> status=idle reason=idle ended=true after 16342s
# Exit 0 = stopped working (idle / exited); 2 = still working at the cap.
# `hc wait --json` shapes seen: working slice -> {"status":"working","ended":false,
# "reason":"timeout"}; a finished/non-agent terminal -> {"status":null,"ended":true,
# "reason":"status"}; idle -> {"status":"idle","ended":false,"reason":"idle"}.
set -u
term="${1:?usage: hc_wait_idle.sh <terminal> [max_minutes]}"
max_min="${2:-720}"
hc_bin="${HC:-$HOME/.local/bin/hc}"
start=$(date +%s)

while :; do
  out=$("$hc_bin" wait "$term" --timeout 390 --json 2>/dev/null)
  parsed=$(printf '%s' "$out" | python3 -c '
import sys, json
try:
    d = json.load(sys.stdin)
except Exception:
    print("|unknown|")
    raise SystemExit
print("%s|%s|%s" % (d.get("status") or "", d.get("reason") or "", "true" if d.get("ended") else "false"))
' 2>/dev/null)
  status=${parsed%%|*}
  rest=${parsed#*|}
  reason=${rest%%|*}
  ended=${rest##*|}

  if [ "$ended" = "true" ] || { [ -n "$status" ] && [ "$status" != "working" ]; }; then
    echo "hc_wait_idle: terminal $term -> status=${status:-none} reason=${reason:-none} ended=${ended} after $(( $(date +%s) - start ))s"
    printf '%s\n' "$out"
    exit 0
  fi
  if [ -z "$status" ] || [ "$reason" = "unknown" ]; then
    sleep 30   # unreadable slice; do not mistake it for idle
  fi

  if [ $(( ( $(date +%s) - start ) / 60 )) -ge "$max_min" ]; then
    echo "hc_wait_idle: terminal $term still ${status:-unknown} after ${max_min}m (cap)"
    exit 2
  fi
done
