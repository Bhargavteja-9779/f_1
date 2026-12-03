#!/usr/bin/env bash
# Commit and push finished replicate checkpoints / units every 10 min while a long run is alive (MASTER_PROMPT C.3/C.4).
# Usage: bash scripts/commit_loop.sh <pid> <log> [EXP=E4]
cd "$(dirname "$0")/.."
PID=$1; LOG=$2; EXP=${3:-E4}
while kill -0 "$PID" 2>/dev/null; do
  sleep 600
  git add "results/runs/$EXP" "$LOG" 2>/dev/null
  if ! git diff --cached --quiet; then
    n=$(find "results/runs/$EXP" -name 'rep_*.pkl.gz' | wc -l); d=$(find "results/runs/$EXP" -name DONE | wc -l)
    git commit -qm "[G.exp] $EXP progress: $d units DONE, $n replicate checkpoints | next: $EXP continues" \
      -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01Hw1gvCRHMSAzrKRN7WwfPC"
    for i in 1 2 3 4; do git push -q origin HEAD && break; sleep $((i*10)); done
  fi
done
