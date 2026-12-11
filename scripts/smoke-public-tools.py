#!/usr/bin/env python3
"""Smoke-test the public Starling Community MCP (stdlib only, no credentials).

  python3 scripts/smoke-public-tools.py [--url https://mcp.warbleoss.org] [--skill PATH]

Fails when:
  1. GET /health is not ok, or mode is not readonly.
  2. tools/list exposes a write tool (scale_deployment, delete_pod, apply_remediation).
  3. A tool that SKILL.md lists as registered is missing from tools/list.
  4. SKILL.md's cluster reads do not match /health: they must all be listed
     when cluster=true and none of them when cluster=false.

SKILL.md marks its tool lists with HTML comments so this script can read them:
  <!-- smoke:registered --> ... line with `tool` names
  <!-- smoke:cluster-reads --> ... line with `tool` names
"""
import argparse
import json
import re
import sys
import urllib.error
import urllib.request

PROTO = "2026-07-28"
WRITE_TOOLS = ("scale_deployment", "delete_pod", "apply_remediation")


def fail(msg):
    print(f"::error::{msg}")
    sys.exit(1)


def http(url, body=None, timeout=30):
    data = None if body is None else json.dumps(body).encode()
    req = urllib.request.Request(url, data=data, method="POST" if data else "GET")
    req.add_header("User-Agent", "starling-community-smoke")
    if data:
        req.add_header("Content-Type", "application/json")
        req.add_header("MCP-Protocol-Version", PROTO)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode())


def skill_tools(path, marker):
    """Return the backticked names on the line that follows `<!-- smoke:marker -->`."""
    text = open(path, encoding="utf-8").read()
    m = re.search(r"<!--\s*smoke:" + re.escape(marker) + r"\s*-->\s*\n([^\n]+)", text)
    if not m:
        fail(f"{path}: missing <!-- smoke:{marker} --> block")
    names = re.findall(r"`([a-z_][a-z0-9_]*)`", m.group(1))
    if not names:
        fail(f"{path}: <!-- smoke:{marker} --> line lists no tools")
    return names


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="https://mcp.warbleoss.org")
    ap.add_argument("--skill", default="skills/starling-community/SKILL.md")
    a = ap.parse_args()
    base = a.url.rstrip("/")

    try:
        health = http(f"{base}/health", timeout=15)
    except (urllib.error.URLError, OSError, ValueError) as e:
        fail(f"{base}/health: {e}")
    print("health", json.dumps({k: health.get(k) for k in ("server", "version", "mode", "status", "cluster", "tools")}))
    if health.get("status") != "ok":
        fail(f"health status={health.get('status')!r}")
    if health.get("mode") != "readonly":
        fail(f"public server must be readonly, got mode={health.get('mode')!r}")

    try:
        resp = http(f"{base}/mcp", {"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    except (urllib.error.URLError, OSError, ValueError) as e:
        fail(f"tools/list: {e}")
    if resp.get("error"):
        fail(f"tools/list: {resp['error']}")
    names = {t["name"] for t in resp["result"]["tools"]}
    print(f"tools/list ({len(names)}):", ", ".join(sorted(names)))

    exposed = [w for w in WRITE_TOOLS if w in names]
    if exposed:
        fail(f"write tools exposed on the public host: {exposed}")

    registered = skill_tools(a.skill, "registered")
    missing = [t for t in registered if t not in names]
    if missing:
        fail(f"{a.skill} lists tools that tools/list does not confirm: {missing}")

    cluster = health.get("cluster") is True
    reads = skill_tools(a.skill, "cluster-reads")
    listed = [t for t in reads if t in names]
    if cluster and len(listed) != len(reads):
        fail(f"cluster=true but these cluster reads are missing: {sorted(set(reads) - set(listed))}")
    if not cluster and listed:
        fail(f"cluster=false but cluster reads are listed: {listed}")

    unlisted = sorted(names - set(registered) - set(reads))
    if unlisted:
        print(f"note: tools/list has tools SKILL.md does not mention: {unlisted}")
    print(f"smoke OK (cluster={cluster})")


if __name__ == "__main__":
    main()
