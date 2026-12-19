#!/usr/bin/env python3
"""
scripts/smoke_test.py — CSC Verification Steward (Template)

CSC Annotation: smoke_test_boundary
Encodes CONTRACT.md claims as executable assertions.
Adapt this template to your project's stack.

Usage: python scripts/smoke_test.py [--live]
Exit code: 0 = all pass, 1 = failures.

This is a TEMPLATE. Replace implementations with your project's logic.
"""
import sys, os, glob

G = "\033[92m"; R = "\033[91m"; Y = "\033[93m"; X = "\033[0m"; B = "\033[1m"
p = f = w = 0

def ok(label): global p; p += 1; print(f"  {G}\u2713{X} {label}")
def no(label, detail=""):
    global f; f += 1; print(f"  {R}\u2717{X} {label}")
    if detail:
        for line in str(detail).split("\n")[:3]:
            print(f"    {R}{line}{X}")
def wa(label): global w; w += 1; print(f"  {Y}\u26a0{X} {label}")
def sec(title): print(f"\n{B}-- {title} --{X}")

live = "--live" in sys.argv
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
_root = os.getcwd()
if _root not in sys.path: sys.path.insert(0, _root)

sec("1. App Boot")
# TODO: Replace with your project's entry point check
# Flask: from app import create_app; app = create_app()
# Django: django.setup()
ok("PLACEHOLDER - implement App Boot check")

sec("2. Dependencies")
# TODO: Check critical imports resolve
ok("PLACEHOLDER - implement dependency check")

sec("3. Registration")
# TODO: Verify blueprints/routes/plugins registered
ok("PLACEHOLDER - implement registration check")

sec("4. Signatures")
# TODO: Verify contract-enforcing function signatures
# import inspect; sig = inspect.signature(fn); assert "param" in sig.parameters
ok("PLACEHOLDER - implement signature checks")

sec("5. File Existence")
# TODO: Check required files exist on disk
ok("PLACEHOLDER - implement file checks")

sec("6. Route Health")
# TODO: Test routes return expected status codes
# Flask: with app.test_client() as c: r = c.get("/health")
# Generic: subprocess.run(["curl", "-f", url])
ok("PLACEHOLDER - implement route checks")

sec("7. Contract Annotations")
count = sum(1 for fp in glob.glob("**/*.py", recursive=True)
            if "__pycache__" not in fp
            for line in open(fp) if "# CONTRACT:" in line)
if count > 0:
    ok(f"{count} inline annotations") if count >= 10 else wa(f"Only {count} (want 10+)")
else:
    wa("No inline annotations found")

sec("8. Governance Scheduler Heartbeats (CONTRACT §6)")
# INVARIANT: every provisioned governance run appends a heartbeat line via
# scripts/governance_heartbeat.py; this gate fails when a scheduler dies.
# Adapt EXPECTED to your provisioned schedules: (run name, max age seconds).
import datetime as _dt
EXPECTED = (
    # ("sweep_stale_locks", 10 * 60),        # e.g. every-60s sweeper
    # ("standing_probe", 4 * 3600),          # e.g. hourly probe
)
HB_LOG = os.path.join(_root, "instance", "governance_heartbeat.log")
if not EXPECTED:
    wa("no expected scheduler heartbeats configured (adapt EXPECTED)")
elif not os.path.isfile(HB_LOG):
    no("heartbeat log missing — provisioned runs are not writing heartbeats", HB_LOG)
else:
    _lines = [ln for ln in open(HB_LOG).read().splitlines() if ln.strip()]
    _now = _dt.datetime.now(_dt.timezone.utc)
    for _name, _max_age in EXPECTED:
        _last = next((ln.split("\t") for ln in reversed(_lines)
                      if len(ln.split("\t")) == 3 and ln.split("\t")[1] == _name), None)
        if _last is None:
            no(f"{_name}: no heartbeat ever recorded")
            continue
        try:
            _ts = _dt.datetime.fromisoformat(_last[0])
            if _ts.tzinfo is None:
                _ts = _ts.replace(tzinfo=_dt.timezone.utc)
        except ValueError:
            no(f"{_name}: unparseable heartbeat timestamp {_last[0]!r}")
            continue
        _age = (_now - _ts).total_seconds()
        if _age > _max_age:
            no(f"{_name} heartbeat STALE: {int(_age)}s old (max {int(_max_age)}s) — scheduler dead?", "\t".join(_last))
        elif int(_last[2]) != 0:
            no(f"{_name} last run FAILED (exit {_last[2]}) at {_last[0]}")
        else:
            ok(f"{_name} heartbeat fresh ({int(_age)}s old, exit 0)")

if live:
    sec("9. Live Checks")
    import urllib.request, ssl
    ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    ok("PLACEHOLDER - implement live HTTPS checks")

sep = "=" * 50; print(f"\n{sep}")
if f == 0: print(f"  {G}{B}ALL {p} CHECKS PASSED{X}")
else: print(f"  {R}{B}{f} FAILED{X} / {p} passed / {w} warnings")
print(f"{sep}\n"); sys.exit(1 if f > 0 else 0)
