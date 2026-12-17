#!/usr/bin/env bash
set -euo pipefail

# Build a BARS-capable Hermes working tree without copying credentials or runtime state.
# Usage:
#   ./scripts/build-bars-hermes-runtime.sh /path/to/pauli-hermes /path/to/hermes-upstream [/path/to/output]
#
# The script intentionally operates on local working trees so a software factory can
# review diffs, run upstream tests, and only then publish/deploy the runtime.

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
SOURCE=${1:-}
UPSTREAM=${2:-}
OUTPUT=${3:-./.bars-runtime}

if [[ -z "$SOURCE" || -z "$UPSTREAM" ]]; then
  echo "usage: $0 <pauli-hermes-source> <clean-hermes-upstream> [output]" >&2
  exit 64
fi

for dir in "$SOURCE" "$UPSTREAM"; do
  [[ -d "$dir" ]] || { echo "missing directory: $dir" >&2; exit 66; }
done

[[ -f "$UPSTREAM/run_agent.py" ]] || {
  echo "upstream does not look like NousResearch/hermes-agent: $UPSTREAM" >&2
  exit 65
}

rm -rf "$OUTPUT"
mkdir -p "$OUTPUT"
cp -a "$UPSTREAM/." "$OUTPUT/"

required=(
  skills/adhd-elegant-simplicity-v2
  skills/agent-maxx
  skills/gauntlet-loop
  skills/hardened-longrun-subagent-harness
  skills/studio/vibe-client-factory
  skills/studio/cinematic-master-editor
  skills/studio/cinematic-2-5d-scenes
  skills/studio/interactive-artifact
  skills/studio/website-design
)

optional=(
  skills/21st-dev-mcp
  skills/agent-reach
  skills/api-opportunity-orchestrator
  skills/art-of-reduction
  skills/autonomous-ai-agents
  skills/browser-hosting-deployer
  skills/local-footage-studio
  skills/scroll-media-operator
  skills/social-drop-factory
  skills/riverside-flow
  skills/youtube-channel-operator
  skills/workflows/sovereign-vps-operator
  skills/studio/awwwards-design-intelligence
  skills/studio/campaign-factory
)

copy_skill() {
  local rel=$1
  local mode=$2
  if [[ ! -d "$SOURCE/$rel" ]]; then
    if [[ "$mode" == required ]]; then
      echo "required skill missing from source: $rel" >&2
      exit 67
    fi
    echo "optional skill absent, skipping: $rel"
    return 0
  fi
  mkdir -p "$OUTPUT/$(dirname "$rel")"
  rm -rf "$OUTPUT/$rel"
  cp -a "$SOURCE/$rel" "$OUTPUT/$rel"
  echo "installed: $rel"
}

for rel in "${required[@]}"; do copy_skill "$rel" required; done
for rel in "${optional[@]}"; do copy_skill "$rel" optional; done

# Install the BARS-native lean router and machine-readable live registry from this repo.
# These contracts are distinct from external skill bodies: a manifest-contract is routable,
# but must not be reported as a physically resolved third-party skill package.
[[ -f "$REPO_ROOT/.agents/skills/bars-skill-router/SKILL.md" ]] || {
  echo "missing BARS router skill" >&2
  exit 68
}
[[ -f "$REPO_ROOT/bars/skills/live-registry.json" ]] || {
  echo "missing BARS live skill registry" >&2
  exit 69
}
[[ -f "$REPO_ROOT/.agents/skills/vibe-engineering/SKILL.md" && -f "$REPO_ROOT/.vibe/manifest.json" ]] || {
  echo "missing pinned Vibe Engineering House skill/manifest" >&2
  exit 71
}
# Pin both the source commit and exact skill body; never package local drift as House law.
EXPECTED_VIBE_SKILL_BLOB="965b4ae6cacae7f270f313ed29cb00f69062c12d"
command -v git >/dev/null 2>&1 || { echo "git required for pinned Vibe House verification" >&2; exit 74; }
git -C "$REPO_ROOT" rev-parse --is-inside-work-tree >/dev/null 2>&1 || { echo "Git metadata required for attribute-aware House hash verification" >&2; exit 75; }
ACTUAL_VIBE_SKILL_BLOB=$(git -C "$REPO_ROOT" hash-object --path ".agents/skills/vibe-engineering/SKILL.md" "$REPO_ROOT/.agents/skills/vibe-engineering/SKILL.md")
[[ "$ACTUAL_VIBE_SKILL_BLOB" == "$EXPECTED_VIBE_SKILL_BLOB" ]] || {
  echo "Vibe House skill body diverged from pinned source" >&2
  exit 72
}
EXPECTED_VIBE_MANIFEST_BLOB="912796062a554fa6cdda6ebb121e85ad1c1964ef"
ACTUAL_VIBE_MANIFEST_BLOB=$(git -C "$REPO_ROOT" hash-object --path ".vibe/manifest.json" "$REPO_ROOT/.vibe/manifest.json")
[[ "$ACTUAL_VIBE_MANIFEST_BLOB" == "$EXPECTED_VIBE_MANIFEST_BLOB" ]] || {
  echo "Vibe House manifest body diverged from pinned BARS contract" >&2
  exit 76
}
PYTHON_BIN=${PYTHON_BIN:-python3}
command -v "$PYTHON_BIN" >/dev/null 2>&1 || PYTHON_BIN=python
command -v "$PYTHON_BIN" >/dev/null 2>&1 || { echo "Python required for House contract" >&2; exit 73; }
"$PYTHON_BIN" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' || { echo "Python 3.8+ required for House contract" >&2; exit 73; }
"$PYTHON_BIN" - "$REPO_ROOT/.vibe/manifest.json" "$REPO_ROOT/bars/hermes-overlay.json" <<'PY'
import json, sys
with open(sys.argv[1], encoding="utf-8") as f:
    m = json.load(f)
with open(sys.argv[2], encoding="utf-8") as f:
    o = json.load(f)
if m.get("sourceCommit") != "ea50f6b889fb67a8068a1289ad5af6de1a9b30b4":
    raise SystemExit("manifest sourceCommit diverged from pinned House source")
if m.get("sourceCommit") != o.get("vibe_house_source_commit"):
    raise SystemExit("Hermes overlay House source disagrees with manifest")
if m.get("version") != "3.0.1":
    raise SystemExit("manifest version is not the pinned House version")
PY
[[ -f "$REPO_ROOT/.agents/skills/composio/SKILL.md" ]] || {
  echo "missing official Composio skill" >&2
  exit 70
}
mkdir -p "$OUTPUT/skills/bars-skill-router" "$OUTPUT/skills/composio" "$OUTPUT/skills/vibe-engineering" "$OUTPUT/.vibe" "$OUTPUT/bars/skills"
cp -a "$REPO_ROOT/.agents/skills/bars-skill-router/." "$OUTPUT/skills/bars-skill-router/"
cp -a "$REPO_ROOT/.agents/skills/composio/." "$OUTPUT/skills/composio/"
cp -a "$REPO_ROOT/.agents/skills/vibe-engineering/SKILL.md" "$OUTPUT/skills/vibe-engineering/SKILL.md"
cp -a "$REPO_ROOT/.vibe/manifest.json" "$OUTPUT/.vibe/manifest.json"
cp -a "$REPO_ROOT/bars/skills/live-registry.json" "$OUTPUT/bars/skills/live-registry.json"
"$PYTHON_BIN" -m json.tool "$OUTPUT/bars/skills/live-registry.json" >/dev/null
"$PYTHON_BIN" -m json.tool "$OUTPUT/skills/composio/SOURCE.json" >/dev/null
"$PYTHON_BIN" -m json.tool "$OUTPUT/.vibe/manifest.json" >/dev/null

echo "installed: skills/bars-skill-router"
echo "installed: skills/composio"
echo "installed: skills/vibe-engineering (pinned House)"
echo "installed: bars/skills/live-registry.json"

mkdir -p "$OUTPUT/bars"
cat > "$OUTPUT/bars/PROFILE.md" <<'PROFILE'
# BARS Hermes profile

BARS is the artist-product and media operator profile.

- use pinned Vibe Engineering House for governance, BARS Loop Engineering for bounded implementation, Hermes for execution
- use Hermes tools/skills rather than simulating actions
- route work through `bars/skills/live-registry.json` and `skills/bars-skill-router`
- prefer one canonical entry point per overlapping skill family
- keep archived/template skill catalogs out of live context unless explicitly requested
- preserve the PARÉ spine as one coherent design doctrine
- prefer scoped APIs/MCP/Composio to browser automation
- preserve source/asset provenance and owner control
- use separate builder and critic for release-bound creative work
- never claim an external action succeeded without evidence
- never claim a manifest-contract skill body is physically installed unless its source path resolves
- require approval for publishing, spending, destructive changes or account mutations
- keep providers replaceable behind adapters
PROFILE

cat > "$OUTPUT/bars/INTEGRATIONS.example.yaml" <<'YAML'
# Example only. Do not commit real secrets.
mcp_servers:
  composio:
    url: "https://connect.composio.dev/mcp"
    # Configure auth in the Hermes runtime according to the current Composio flow.

providers:
  opensuno:
    url: "${OPENSUNO_URL}"
  visual_provider:
    url: "${VISUAL_PROVIDER_URL}"
YAML

# Secret/auth state must never be carried from the customized source tree.
find "$OUTPUT" -type f \( \
  -name '.env' -o \
  -name 'auth.json' -o \
  -name '*credential*' -o \
  -name '*token*' \
\) -print > "$OUTPUT/bars/secret-scan-candidates.txt"

if [[ -s "$OUTPUT/bars/secret-scan-candidates.txt" ]]; then
  echo "review required: possible secret-bearing files exist in the clean upstream/output tree" >&2
  cat "$OUTPUT/bars/secret-scan-candidates.txt" >&2
fi

cat > "$OUTPUT/bars/BUILD_RECEIPT.txt" <<EOF
BARS overlay built: $(date -u +%Y-%m-%dT%H:%M:%SZ)
source=$SOURCE
upstream=$UPSTREAM
output=$OUTPUT
required_skills=${#required[@]}
optional_skills=${#optional[@]}
bars_router_skill=installed
bars_live_registry=installed
composio_skill=installed
vibe_house_skill=installed
status=BUILT_NOT_VERIFIED
next=run upstream tests, start Hermes API server, then execute BARS integration smoke tests
EOF

echo
cat "$OUTPUT/bars/BUILD_RECEIPT.txt"
