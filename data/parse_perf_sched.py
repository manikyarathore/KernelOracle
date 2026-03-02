"""
parse_perf_sched.py
-------------------
Parses `sudo perf sched map > out_bigdataset.txt` output into a clean CSV.

Usage:
    python parse_perf_sched.py --input out_bigdataset.txt --output scheduling_data_out_bigdataset.csv

Output columns (matches original KernelOracle dataset format):
    index, timestamp, task_name, pid, time_delta
"""

import re
import csv
import argparse
from pathlib import Path

# ── Regex patterns ────────────────────────────────────────────────────────────

# Matches the scheduled slot: e.g. *A0, *B1, *Z9
SCHEDULED_RE = re.compile(r'\*([A-Z]\d+)')

# Matches the timestamp: e.g. 11243.853881 secs
TIMESTAMP_RE = re.compile(r'(\d+\.\d+)\s+secs')

# Matches slot definition: e.g. A0 => migration/0:18
#   - task names can contain letters, digits, /, -, _, .
SLOT_DEF_RE  = re.compile(r'\b([A-Z]\d+)\s*=>\s*([\w/\-.:+]+):(\d+)')

# ── Parser ────────────────────────────────────────────────────────────────────

def parse(input_path: str, output_path: str):
    slot_to_task = {}   # slot_id -> (task_name, pid)
    events = []

    skipped = 0
    total   = 0

    with open(input_path, 'r', errors='replace') as fh:
        for line in fh:
            total += 1

            # --- 1. Extract timestamp ---
            ts_match = TIMESTAMP_RE.search(line)
            if not ts_match:
                skipped += 1
                continue
            timestamp = float(ts_match.group(1))

            # --- 2. Update slot → task mapping (may appear multiple times) ---
            for m in SLOT_DEF_RE.finditer(line):
                slot      = m.group(1)
                task_name = m.group(2)
                pid       = int(m.group(3))
                slot_to_task[slot] = (task_name, pid)

            # --- 3. Find the scheduled slot (marked with *) ---
            sched_match = SCHEDULED_RE.search(line)
            if not sched_match:
                skipped += 1
                continue
            scheduled_slot = sched_match.group(1)

            if scheduled_slot not in slot_to_task:
                # Slot appeared but was never defined yet — skip
                skipped += 1
                continue

            task_name, pid = slot_to_task[scheduled_slot]
            events.append((timestamp, task_name, pid))

    if not events:
        print("⚠️  No events parsed — check your input file path / format.")
        return

    # --- 4. Compute time deltas ---
    rows = []
    for i, (ts, task, pid) in enumerate(events):
        if i == 0:
            delta = 0.0
        else:
            delta = round((ts - events[i-1][0]) * 1000, 6)  # milliseconds
            if delta < 0:
                delta = 0.0  # clock wrap / anomaly guard
        rows.append((i, ts, task, pid, delta))

    # --- 5. Write CSV ---
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['index', 'timestamp', 'task_name', 'pid', 'time_delta_ms'])
        writer.writerows(rows)

    # --- 6. Summary ---
    duration = events[-1][0] - events[0][0]
    unique_tasks = len(set(t for _, t, _ in events))
    unique_pids  = len(set(p for _, _, p in events))

    print(f"\n✅  Parsing complete!")
    print(f"   Input lines  : {total:,}")
    print(f"   Skipped lines: {skipped:,}")
    print(f"   Events parsed: {len(events):,}")
    print(f"   Unique tasks : {unique_tasks}")
    print(f"   Unique PIDs  : {unique_pids}")
    print(f"   Duration     : {duration:.3f} seconds")
    print(f"   Output CSV   : {out.resolve()}")

    # Top 10 tasks
    from collections import Counter
    counts = Counter(t for _, t, _ in events)
    print(f"\n   Top 10 tasks by schedule count:")
    for task, count in counts.most_common(10):
        pct = count / len(events) * 100
        print(f"     {task:<30s} {count:>8,}  ({pct:.1f}%)")


# ── CLI ───────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Parse perf sched map output to CSV')
    parser.add_argument('--input',  default='out_bigdataset.txt',
                        help='Path to perf sched map output file')
    parser.add_argument('--output', default='data/scheduling_data_out_bigdataset.csv',
                        help='Path to write output CSV')
    args = parser.parse_args()
    parse(args.input, args.output)
