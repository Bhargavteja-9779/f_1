#!/usr/bin/env python3
"""Check that every step marked complete in STATE/state.json has its expected outputs."""
import json, sys, glob
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    "C.1": ["MASTER_PROMPT.md", "CLAUDE.md", "STATE/project.json", "STATE/state.json"],
    "D.1-5": ["journal_selection/journal_comparison.md", "journal_selection/journal_verification.md",
              "journal_selection/selected_journal.md", "journal_selection/timeline_samples/*.csv"],
    "D.6": ["journal_selection/author_guidelines.md"],
    "E.1": ["literature/search_log.csv"],
    "E.2": ["literature/candidates.md", "STATE/siblings.md"],
    "E.3": ["literature/kill_test.md"],
    "E.4": ["literature/matrix.csv", "literature/gap_statement.md"],
    "E.5": ["literature/novelty_map.md"],
    "E.6.1": ["benchmark/reference_set.csv"],
    "E.6.2": ["benchmark/rubric_scores.csv"],
    "E.6.gate": ["benchmark/our_scores.csv", "benchmark/benchmark_report_v*.md"],
    "F.2": ["experiments/PREREGISTRATION.md"],
    "F.3": ["data/DATASETS.md", "scripts/get_data.py"],
    "F.4": ["data/LEAKAGE_AUDIT.md"],
    "G.1": ["run_all.py", "requirements.txt", "scripts/setup_env.sh"],
    "G.exp": ["results/raw_results.csv", "results/statistics.json"],
    "H.1": ["figures", "tables"],
    "K.3": ["manuscript/Final_Manuscript.docx"],
}

def main():
    state = json.loads((ROOT / "STATE/state.json").read_text())
    bad = 0
    for step in state.get("completed_steps", []):
        for pat in EXPECTED.get(step, []):
            if not glob.glob(str(ROOT / pat)):
                print(f"MISMATCH: step {step} complete but missing {pat}")
                bad += 1
    print("verify_state: OK" if bad == 0 else f"verify_state: {bad} mismatches")
    return 1 if bad else 0

if __name__ == "__main__":
    sys.exit(main())
