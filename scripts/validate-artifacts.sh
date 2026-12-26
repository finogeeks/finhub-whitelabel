#!/usr/bin/env bash
# Soft P0: required files present; JSON parse for platform-settings + persona pack.
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"

REQUIRED=(
  README.md
  branding/platform-settings.json
  branding/theme-tokens.json
  branding/README.md
  branding/assets/acme-mark.svg
  branding/assets/acme-wordmark.svg
  branding/assets/favicon.svg
  branding/assets/og-acme.svg
  persona-templates.json
  deploy/compose/docker-compose.whitelabel.override.yml
  deploy/helm/values-whitelabel.yaml
  deploy/oauth-provider.env.example
  deploy/features.yaml.example
  deploy/durable-execution.env.example
  deploy/enabled-capabilities.json
  docs/acceptance.md
  docs/persona-pack-pin.md
  docs/customize.md
  docs/smoke-checklist.md
  skills/finhub-deploy/SKILL.md
  skills/finhub-brand/SKILL.md
  scripts/brand_validation_limits.json
)

missing=0
for f in "${REQUIRED[@]}"; do
  if [[ ! -e "$f" ]]; then
    echo "MISSING: $f" >&2
    missing=1
  fi
done

if command -v python3 >/dev/null 2>&1; then
  python3 - <<'PY'
import json, sys
from pathlib import Path
root = Path(".")
for rel in ("branding/platform-settings.json", "persona-templates.json", "branding/theme-tokens.json"):
    p = root / rel
    try:
        json.loads(p.read_text())
    except Exception as e:
        print(f"INVALID JSON: {rel}: {e}", file=sys.stderr)
        sys.exit(1)
# persona pack sanity
pack = json.loads((root / "persona-templates.json").read_text())
assert pack.get("sync_mode") == "replace_platform", "persona-templates.json: sync_mode must be replace_platform"
templates = pack.get("templates") or []
assert templates, "persona-templates.json: templates must be non-empty"
defaults = [t for t in templates if t.get("is_default")]
assert len(defaults) == 1, "persona-templates.json: exactly one is_default template"
# capability declaration: every ID must be a non-Core row of docs/acceptance.md
import re
caps_path = root / "deploy/enabled-capabilities.json"
try:
    caps = json.loads(caps_path.read_text())
except Exception as e:
    print(f"INVALID JSON: deploy/enabled-capabilities.json: {e}", file=sys.stderr)
    sys.exit(1)
enabled = caps.get("enabled") if isinstance(caps, dict) else None
if caps.get("version") != 1 or not isinstance(enabled, list) or not all(isinstance(i, str) for i in enabled):
    print('deploy/enabled-capabilities.json: expected {"version": 1, "enabled": [IDs]}', file=sys.stderr)
    sys.exit(1)
row_defaults = {}
for line in (root / "docs/acceptance.md").read_text().splitlines():
    m = re.match(r"^\| ([A-Z]+-\d+) \|", line)
    if m:
        row_defaults[m.group(1)] = line.rstrip().rstrip("|").rsplit("|", 1)[-1].strip()
for cap in enabled:
    if cap not in row_defaults:
        print(f"deploy/enabled-capabilities.json: unknown acceptance ID {cap}", file=sys.stderr)
        sys.exit(1)
    if row_defaults[cap] == "Core":
        print(f"deploy/enabled-capabilities.json: {cap} is Core (always required); list only Opt-in or This release IDs", file=sys.stderr)
        sys.exit(1)
print("JSON OK:", "branding/platform-settings.json", "persona-templates.json", "branding/theme-tokens.json", "deploy/enabled-capabilities.json")
PY
else
  echo "WARN: python3 not found; skipping JSON parse" >&2
fi

if [[ "$missing" -ne 0 ]]; then
  echo "validate-artifacts: FAIL (missing files)" >&2
  exit 1
fi

# api-gateway nginx serves /usr/share/nginx/html. A mount at /static/branding
# leaves /static/branding/... as the SPA catch-all (200 text/html).
if ! grep -q ':/usr/share/nginx/html/static/branding:ro' deploy/compose/docker-compose.whitelabel.override.yml; then
  echo "validate-artifacts: compose overlay must mount branding assets at /usr/share/nginx/html/static/branding" >&2
  exit 1
fi
if grep -q ':/static/branding:ro' deploy/compose/docker-compose.whitelabel.override.yml; then
  echo "validate-artifacts: compose overlay must not mount branding assets at /static/branding" >&2
  exit 1
fi
if ! grep -q 'assetsMountPath: /usr/share/nginx/html/static/branding' deploy/helm/values-whitelabel.yaml; then
  echo "validate-artifacts: Helm assetsMountPath must be /usr/share/nginx/html/static/branding" >&2
  exit 1
fi

if command -v python3 >/dev/null 2>&1; then
  python3 "$ROOT/scripts/validate-branding.py" || exit 1
  python3 "$ROOT/scripts/validate-flags.py" || exit 1
else
  echo "WARN: python3 not found; skipping validate-branding.py and validate-flags.py" >&2
fi

echo "validate-artifacts: PASS"
exit 0
