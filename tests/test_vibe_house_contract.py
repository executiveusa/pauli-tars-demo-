"""BARS must route through one pinned Vibe House without replacing Loop Engineering."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
manifest=json.loads((ROOT/".vibe/manifest.json").read_text())
overlay=json.loads((ROOT/"bars/hermes-overlay.json").read_text())
skill=(ROOT/".agents/skills/vibe-engineering/SKILL.md").read_text()
agents=(ROOT/"AGENTS.md").read_text()
build=(ROOT/"scripts/build-bars-hermes-runtime.sh").read_text()
assert manifest["version"]=="3.0.1"
assert manifest["sourceCommit"]=="ea50f6b889fb67a8068a1289ad5af6de1a9b30b4"
assert "Verify It Before Everything" in skill
assert "INTENT → SPEC → PLAN → BUILD → PROOF → COUNCIL → JUDGE → SHIP → OPERATE" in skill
assert ".agents/skills/loop-engineering/SKILL.md" in (ROOT/".agents/skills/loop-engineering/HERMES-HANDOFF.md").read_text()
assert overlay["local_vibe_house_skill"]==".agents/skills/vibe-engineering"
assert overlay["vibe_house_source_commit"]==manifest["sourceCommit"]
assert "Vibe Engineering — active House governor" in agents
assert 'cp -a "$REPO_ROOT/.agents/skills/vibe-engineering/." "$OUTPUT/skills/vibe-engineering/"' in build
assert 'cp -a "$REPO_ROOT/.vibe/manifest.json" "$OUTPUT/.vibe/manifest.json"' in build
assert 'cp -a "$REPO_ROOT/.vibe/." ' not in build
assert "VIBE-HOUSE-ADAPTER.md" in agents
assert "two security audits" in (ROOT/"docs/VIBE-HOUSE-ADAPTER.md").read_text()
assert 'EXPECTED_VIBE_SKILL_BLOB="965b4ae6cacae7f270f313ed29cb00f69062c12d"' in build
assert 'git hash-object "$REPO_ROOT/.agents/skills/vibe-engineering/SKILL.md"' in build
assert 'm.get("sourceCommit") == o.get("vibe_house_source_commit")' in build
assert "status=BUILT_NOT_VERIFIED" in build
print("PASS BARS pinned House skill, manifest, agent entrypoint, and Hermes overlay")
