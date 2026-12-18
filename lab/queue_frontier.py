"""Read-only staffing sensitivity for the published synthetic work queue."""
import csv
import json
from pathlib import Path

from ops import queue

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / "public"
SCENARIOS = (
    "baseline", "arrival surge", "staff shortage", "slower reviews",
    "missing PD", "combined stress", "day 7 closure",
)
MAX_STAFF = 1000


def peak_backlog(rows):
    return max(row[4] for row in rows)


def check_published_queue(rate, public_queue):
    # Preserve the release evidence and reproduce all of its 210 observations.
    expected = [[mode, *row] for mode in range(len(SCENARIOS)) for row in queue(rate, mode, staff=100)]
    with public_queue.open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream)
        if next(reader, None) != ["stress", "day", "incoming", "capacity", "done", "backlog", "overdue"]:
            raise ValueError("Unexpected queue evidence header")
        published = [[int(value) for value in row] for row in reader]
    if published != expected:
        raise ValueError("Calculated queue rows do not match the published evidence")
    return len(expected)


def staffing_frontier(rate, modes=range(len(SCENARIOS))):
    results = []
    for mode in modes:
        example = queue(rate, mode, staff=132)
        threshold = next(
            (headcount for headcount in range(1, MAX_STAFF + 1)
             if peak_backlog(queue(rate, mode, staff=headcount)) == 0), None
        )
        closure = example[6] if mode == 6 else None
        row = {
            "scenario": SCENARIOS[mode],
            "at_132_peak_backlog": peak_backlog(example),
            "at_132_day_30_backlog": example[-1][4],
            "minimum_headcount_for_zero_daily_backlog": threshold,
        }
        if threshold is None:
            row["constraint"] = (
                f"Day {closure[0]} closes regardless of staffing and receives {closure[1]} cases"
                if closure and closure[1] > 0 and closure[2] == 0
                else f"No qualifying result within {MAX_STAFF} modeled staff"
            )
        results.append(row)
    return results


def main():
    study = json.loads((PUBLIC / "study.json").read_text(encoding="utf-8"))
    selected = study["grid"][study["presets"][1]]
    if selected["cfg"] != [20, 35, 0, 0]:
        raise ValueError("Unexpected published 20% preset")
    rate = selected["M"][0] / study["q"]["mature"]
    matched = check_published_queue(rate, PUBLIC / "queue.csv")
    print(json.dumps({
        "policy": selected["cfg"],
        "modeled_review_share": rate,
        "published_rows_reproduced": matched,
        "assumptions": "Synthetic 30-day portfolio: 10,000 cases/day, 8h days, 80% utilization, 10 min/review, empty opening queue",
        "objective": "Zero backlog at the end of every modeled day, not merely on day 30",
        "frontier": staffing_frontier(rate),
        "boundary": "Capacity sensitivities only. The frozen HOLD decision remains unchanged.",
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
