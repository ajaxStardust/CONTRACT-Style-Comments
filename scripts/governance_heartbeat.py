#!/usr/bin/env python3
"""governance_heartbeat.py — one-line heartbeat writer for governance schedulers (DELTA-669).

Every externally provisioned governance run (lock sweeper, standing provenance
probe, DELTALOG rotation probe) appends exactly one tab-separated line to
instance/governance_heartbeat.log on completion:

    <ISO-8601 UTC>\t<script-name>\t<exit_code>

contract/scripts/smoke_test.py Check 7 asserts each expected script has a fresh
heartbeat with exit_code 0, converting "the scheduler silently died" from a
discipline dependency into a failed governance gate (CONTRACT §1 Lock Watchdog /
§6 Verification Enforcement).

Usage:
    from governance_heartbeat import write_heartbeat
    write_heartbeat("sweep_stale_roundtable_locks", 0)

    # or standalone:
    ./env/bin/python scripts/governance_heartbeat.py <script-name> <exit_code>
"""
import datetime
import os
import sys

_PROJECT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HEARTBEAT_LOG = os.path.join(_PROJECT_DIR, "instance", "governance_heartbeat.log")


def write_heartbeat(name: str, exit_code: int) -> bool:
    """Append one heartbeat line. Never raises — a heartbeat failure must not
    mask the scheduler's own exit code."""
    try:
        os.makedirs(os.path.dirname(HEARTBEAT_LOG), exist_ok=True)
        ts = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
        with open(HEARTBEAT_LOG, "a", encoding="utf-8") as f:
            f.write(f"{ts}\t{name}\t{int(exit_code)}\n")
        return True
    except Exception:
        return False


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.stderr.write("usage: governance_heartbeat.py <script-name> <exit_code>\n")
        sys.exit(2)
    ok = write_heartbeat(sys.argv[1], int(sys.argv[2]))
    sys.exit(0 if ok else 1)
