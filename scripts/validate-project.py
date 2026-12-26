#!/usr/bin/env python3
"""Validate AI-OS component selections and Live-build init-system choices."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
config = json.loads((root / "languages/components.json").read_text(encoding="utf-8"))
allowed = {"keep", "remove", "later"}
for section in ("languages", "outputs"):
    items = config.get(section)
    if not isinstance(items, list) or not items:
        raise SystemExit(f"{section}: expected a non-empty list")
    ids = set()
    for item in items:
        if item.get("status") not in allowed:
            raise SystemExit(f"{section}: invalid status for {item.get('id')}")
        if not item.get("id") or item["id"] in ids:
            raise SystemExit(f"{section}: missing or duplicate id: {item.get('id')}")
        if not item.get("purpose"):
            raise SystemExit(f"{section}: missing purpose for {item['id']}")
        ids.add(item["id"])

packages = (root / "live-build/config/package-lists/ai-os.list.chroot").read_text(encoding="utf-8").splitlines()
if "live-config" in packages:
    raise SystemExit("Do not install generic live-config together with live-config-systemd.")
if "live-config-systemd" not in packages:
    raise SystemExit("live-config-systemd must be present for the systemd live session.")
print("AI-OS configuration checks passed.")
