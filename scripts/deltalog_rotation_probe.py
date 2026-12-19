#!/usr/bin/env python3
"""deltalog_rotation_probe.py — cold-archive existence probe for the DELTALOG
hot/cold monthly split (DELTA-669; rotation policy per DELTA-648).

Checks that the PREVIOUS calendar month has been rotated verbatim into
contract/DELTALOG_ARCHIVE/deltalog-YYYY-MM.md:

    day-of-month <= GRACE_DAYS  -> exit 0 (rotation still inside grace window)
    archive present             -> exit 0
    archive missing past grace  -> exit 1 (rotation overdue)

Read-only against the corpus: this probe never edits governance files — the
rotation itself stays a human/steward act (lossless verbatim move + Archive
Index row per the DELTALOG rotation policy).
"""
import datetime
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from governance_heartbeat import write_heartbeat

_PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARCHIVE_DIR = os.path.join(_PROJECT_DIR, "contract", "DELTALOG_ARCHIVE")

GRACE_DAYS = 7  # closed month must be archived by day 7 of the next month


def run_probe() -> int:
    today = datetime.date.today()
    first_of_month = today.replace(day=1)
    prev_last_day = first_of_month - datetime.timedelta(days=1)
    prev_month = f"{prev_last_day.year:04d}-{prev_last_day.month:02d}"
    archive_path = os.path.join(ARCHIVE_DIR, f"deltalog-{prev_month}.md")

    if os.path.isfile(archive_path) and os.path.getsize(archive_path) > 0:
        print(f"[deltalog_rotation_probe] OK: {os.path.basename(archive_path)} present")
        return 0

    if today.day <= GRACE_DAYS:
        print(
            f"[deltalog_rotation_probe] GRACE: {prev_month} archive not yet present "
            f"(day {today.day}/{GRACE_DAYS} of {today.strftime('%Y-%m')})"
        )
        return 0

    print(
        f"[deltalog_rotation_probe] OVERDUE: {archive_path} missing after "
        f"{GRACE_DAYS}-day grace — rotate the closed month verbatim per "
        f"DELTALOG rotation policy (DELTA-648)"
    )
    return 1


if __name__ == "__main__":
    code = 1
    try:
        code = run_probe()
    except Exception as exc:  # noqa: BLE001 — probe must report, never crash silently
        print(f"[deltalog_rotation_probe] ERROR: {exc!r}")
        code = 1
    write_heartbeat("deltalog_rotation_probe", code)
    sys.exit(code)
