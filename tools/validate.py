#!/usr/bin/env python3
"""Validate all registry items: schema, unique ids, unique match keys, relation targets."""
import json
import sys
from collections import defaultdict
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator, FormatChecker

ROOT = Path(__file__).resolve().parent.parent
schema = json.loads((ROOT / "schema" / "item.schema.json").read_text())
validator = Draft202012Validator(schema, format_checker=FormatChecker())

errors = []
items = {}
for f in sorted((ROOT / "items").glob("*/*.yaml")):
    rel = f.relative_to(ROOT)
    if f.stem in items:
        errors.append(f"{rel}: duplicate id '{f.stem}' (also {items[f.stem][0]})")
        continue
    try:
        data = yaml.safe_load(f.read_text())
    except yaml.YAMLError as e:
        errors.append(f"{rel}: invalid YAML: {e}")
        continue
    for e in validator.iter_errors(data):
        errors.append(f"{rel}: {'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}")
    if isinstance(data, dict) and data.get("category") != f.parent.name:
        errors.append(f"{rel}: category '{data.get('category')}' does not match folder '{f.parent.name}'")
    items[f.stem] = (rel, data or {})

claims = defaultdict(list)
for iid, (rel, data) in items.items():
    m = data.get("match", {}) or {}
    for key in ("ha_device", "mac"):
        for v in m.get(key, []):
            claims[(key, v)].append(iid)
    if "zigbee_ieee" in m:
        claims[("zigbee_ieee", m["zigbee_ieee"])].append(iid)
    for r in data.get("relations", []) or []:
        if r.get("target") not in items:
            errors.append(f"{rel}: relation target '{r.get('target')}' does not exist")
for (key, v), owners in claims.items():
    if len(owners) > 1:
        errors.append(f"{key} {v} claimed by several items: {', '.join(owners)}")

if errors:
    print("\n".join(errors))
    print(f"\n{len(errors)} error(s) in {len(items)} items")
    sys.exit(1)
print(f"OK - {len(items)} items valid")
