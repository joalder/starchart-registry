# Starchart Registry

The data behind **Starchart** – the map of everything digital in the Spacepanda household: network, platforms,
smart-home devices, appliances, self-hosted services and the cloud services they depend on.

This repo only holds what **cannot be discovered** automatically. The Starchart collector merges it with live data
from Home Assistant, UniFi, Zigbee2MQTT, Authentik and Kubernetes, and computes health, relationships and drift.

## Layout

```
items/<category>/<id>.yaml   one file per thing we own or run; file name = id
schema/item.schema.json      JSON Schema for items (editor autocomplete via the yaml-language-server header)
tools/validate.py            schema + consistency checks (also run in CI)
reports/                     one-off reports (e.g. the initial seed)
floorplans/                  floor SVGs for the "Haus" view (to come)
```

## Item in a nutshell

```yaml
# yaml-language-server: $schema=../../schema/item.schema.json
name: Türklingel                 # German display name
category: security
criticality: high                # high = alert now, medium = morning digest, low = dashboard only
visible_to: [jonas, isa]
match:                           # how live data is linked; usually filled by the collector's drift PRs
  ha_device: [fdf70424ede3890c47fe5e55391e5a9e]
  mac: ["c4:8b:66:0e:c6:8a"]
links:
  manual: https://…
  login: "1password://Reolink"   # pointer only, never a secret
relations:                       # only what can't be discovered (power, wiring, manual dependencies)
  - {type: powered_by, target: netzteil-eingang}
notes: |
  Klingelt manchmal nicht – Wi-Fi signal at the door is weak.
```

What **not** to put here: model, firmware, IP, area (if set in HA), integration, protocol, which AP a device is
connected to, k8s placement, Authentik protection. The collector discovers all of that.

## Workflow

- Humans edit on branches and merge via PR (or push directly – it's your repo).
- The collector bot only pushes to `starchart/*` branches and opens PRs (rolling `starchart/drift` PR with stub items
  for undocumented devices). It never merges.
- `python3 tools/validate.py` must pass (CI enforces it).

## Seed

The initial items were generated on 2026-11-30 from the live HA device registry, the UniFi trackers and the `homelab`
repo. Each seeded file carries a `# seed:` comment with the source model/integration. Names and categories are
heuristic – fix freely. See [reports/2026-11-30-seed.md](reports/2026-11-30-seed.md) for what needs cleanup.
