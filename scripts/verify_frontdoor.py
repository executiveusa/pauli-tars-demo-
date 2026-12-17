#!/usr/bin/env python3
"""Static contract for the current BARS watercolor entry to the /agent cockpit.

This replaces the obsolete pre-Hendrix 3D scene contract; it checks real
navigation, accessibility, and narrow API surface, not remote runtime health.
"""
from pathlib import Path
import hashlib
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
HTML = (ROOT / "static/frontdoor.html").read_text(encoding="utf-8")
SERVER = (ROOT / "server.py").read_text(encoding="utf-8")

required = [
    "<title>BARS · Seattle</title>",
    'id="stage"',
    'id="artLayer"',
    'id="enterBtn"',
    'href="/agent"',
    'id="trailPlay"',
    'id="trailNext"',
    "prefers-reduced-motion",
    "window.location.href = '/agent'",
    "boundedFetch('/api/trailmixx/state')",
    "fetch('/api/trailmixx/command'",
    "AbortController",
    "controller.abort()",
    "clearTimeout(timer)",
    "trailPollPending",
    "trailCommandPending",
    "trailPlay.disabled = true",
    "Command not confirmed",
    "method: 'POST'",
    "source: 'bars-intro'",
]
missing = [needle for needle in required if needle not in HTML]
if missing:
    raise SystemExit(f"current watercolor frontdoor contract missing: {missing}")

# The only direct fetches allowed are the bounded helper and the acknowledged
# side-effecting Trail Mixx POST (which must not be aborted).
if re.findall(r"boundedFetch\(['\"]([^'\"]+)['\"]", HTML) != ["/api/trailmixx/state"]:
    raise SystemExit("unexpected bounded frontdoor endpoint")
if len(re.findall(r"\bfetch\s*\(", HTML)) != 2:
    raise SystemExit("frontdoor added an unreviewed direct fetch call")
if "fetch('/api/trailmixx/command'" not in HTML:
    raise SystemExit("Trail Mixx command request missing")
if "trailCommandPending = true" not in HTML or "trailCommandPending = false" not in HTML:
    raise SystemExit("side-effecting Trail Mixx commands must be single-flight")
if re.search(r"\btars\b", HTML, re.I):
    raise SystemExit("legacy TARS product copy in BARS frontdoor")
if '"/agent"' not in SERVER or "frontdoor.html" not in SERVER:
    raise SystemExit("server must route frontdoor and cockpit")
if 'self.send_header("Content-Type", "text/html; charset=utf-8")' not in SERVER:
    raise SystemExit("server must serve HTML with correct Content-Type")

# The cockpit is intentionally shipped from both static and root paths.
a = hashlib.sha256((ROOT / "index.html").read_bytes()).hexdigest()
b = hashlib.sha256((ROOT / "static/index.html").read_bytes()).hexdigest()
if a != b:
    print("DRIFT: index.html and static/index.html differ", file=sys.stderr)
    sys.exit(1)
print("BARS watercolor frontdoor contract + index sync: PASS")
