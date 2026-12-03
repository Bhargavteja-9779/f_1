#!/usr/bin/env bash
# Commit and push finished E4 replicate checkpoints / units every 10 min while a long run is alive (MASTER_PROMPT C.3/C.4).
cd "$(dirname "$0")/.."
PID=$1; LOG=$2
while kill -0 "$PID" 2>/dev/null; do
  sleep 600
  git add results/runs/E4 "$LOG" 2>/dev/null
  if ! git diff --cached --quiet; then
    n=$(find results/runs/E4 -name 'rep_*.pkl.gz' | wc -l); d=$(find results/runs/E4 -name DONE | wc -l)
    git commit -qm "[G.exp] E4 progress: $d units DONE, $n replicate checkpoints | next: E4 continues" \
      -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -m "Claude-Session: https://claude.ai/code/session_01Hw1gvCRHMSAzrKRN7WwfPC"
    for i in 1 2 3 4; do git push -q origin HEAD && break; sleep $((i*10)); done
  fi
done
