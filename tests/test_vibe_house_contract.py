"""BARS must route through one pinned Vibe House without replacing Loop Engineering."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
manifest=json.loads((ROOT/".vibe/manifest.json").read_text())
overlay=json.loads((ROOT/"bars/hermes-overlay.json").read_text())
skill=(ROOT/".agents/skills/vibe-engineering/SKILL.md").read_text()
agents=(ROOT/"AGENTS.md").read_text()
build=(ROOT/"scripts/build-bars-hermes-runtime.sh").read_text()
if not (manifest["version"]=="3.0.1"):
    raise AssertionError("Vibe House contract check 1 failed")
if not (manifest["sourceCommit"]=="ea50f6b889fb67a8068a1289ad5af6de1a9b30b4"):
    raise AssertionError("Vibe House contract check 2 failed")
if not ("Verify It Before Everything" in skill):
    raise AssertionError("Vibe House contract check 3 failed")
if not ("INTENT → SPEC → PLAN → BUILD → PROOF → COUNCIL → JUDGE → SHIP → OPERATE" in skill):
    raise AssertionError("Vibe House contract check 4 failed")
if not (".agents/skills/loop-engineering/SKILL.md" in (ROOT/".agents/skills/loop-engineering/HERMES-HANDOFF.md").read_text()):
    raise AssertionError("Vibe House contract check 5 failed")
if not (overlay["local_vibe_house_skill"]==".agents/skills/vibe-engineering"):
    raise AssertionError("Vibe House contract check 6 failed")
if not (overlay["vibe_house_source_commit"]==manifest["sourceCommit"]):
    raise AssertionError("Vibe House contract check 7 failed")
if not ("Vibe Engineering — active House governor" in agents):
    raise AssertionError("Vibe House contract check 8 failed")
if not ('cp -a "$REPO_ROOT/.agents/skills/vibe-engineering/SKILL.md" "$OUTPUT/skills/vibe-engineering/SKILL.md"' in build):
    raise AssertionError("Vibe House contract check 9 failed")
if not ('cp -a "$REPO_ROOT/.vibe/manifest.json" "$OUTPUT/.vibe/manifest.json"' in build):
    raise AssertionError("Vibe House contract check 10 failed")
if not (' .vibe/.' not in build):
    raise AssertionError("Vibe House contract check 11 failed")
if not ("VIBE-HOUSE-ADAPTER.md" in agents):
    raise AssertionError("Vibe House contract check 12 failed")
if not ("two security audits" in (ROOT/"docs/VIBE-HOUSE-ADAPTER.md").read_text()):
    raise AssertionError("Vibe House contract check 13 failed")
if not ('EXPECTED_VIBE_SKILL_BLOB="965b4ae6cacae7f270f313ed29cb00f69062c12d"' in build):
    raise AssertionError("Vibe House contract check 14 failed")
if not ('hash-object --path ".agents/skills/vibe-engineering/SKILL.md"' in build):
    raise AssertionError("Vibe House contract check 15 failed")
if not ('m.get("sourceCommit") != o.get("vibe_house_source_commit")' in build):
    raise AssertionError("Vibe House contract check 16 failed")
if ".vibe/." in build:
    raise AssertionError("Broad Vibe directory copy is forbidden")
if not ('EXPECTED_VIBE_MANIFEST_BLOB="912796062a554fa6cdda6ebb121e85ad1c1964ef"' in build):
    raise AssertionError("Pinned manifest content hash missing")
if not ("status=BUILT_NOT_VERIFIED" in build):
    raise AssertionError("Vibe House contract check 17 failed")
print("PASS BARS pinned House skill, manifest, agent entrypoint, and Hermes overlay")

# Execute the actual overlay builder against a disposable Hermes stub. Inspect output, not text.
import tempfile
import subprocess
with tempfile.TemporaryDirectory(prefix="bars-vibe-house-") as tmp:
    base = Path(tmp)
    pauli = base/"pauli-hermes"
    upstream = base/"upstream"
    output = base/"output"
    (upstream/"run_agent.py").parent.mkdir(parents=True)
    (upstream/"run_agent.py").write_text("# stub for overlay contract test\n")
    required = [
        "skills/adhd-elegant-simplicity-v2",
        "skills/agent-maxx",
        "skills/gauntlet-loop",
        "skills/hardened-longrun-subagent-harness",
        "skills/studio/vibe-client-factory",
        "skills/studio/cinematic-master-editor",
        "skills/studio/cinematic-2-5d-scenes",
        "skills/studio/interactive-artifact",
        "skills/studio/website-design",
    ]
    for rel in required:
        path = pauli/rel
        path.mkdir(parents=True, exist_ok=True)
        (path/"SKILL.md").write_text("# test fixture\n")
    proc = subprocess.run(
        ["bash", str(ROOT/"scripts/build-bars-hermes-runtime.sh"), str(pauli), str(upstream), str(output)],
        cwd=ROOT, capture_output=True, text=True, check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError("Hermes overlay build failed: " + proc.stderr[-1500:])
    if not ((output/"skills/vibe-engineering/SKILL.md").read_bytes() == (ROOT/".agents/skills/vibe-engineering/SKILL.md").read_bytes()):
        raise AssertionError("Vibe House contract check 18 failed")
    if not (sorted(p.name for p in (output/"skills/vibe-engineering").iterdir()) == ["SKILL.md"]):
        raise AssertionError("extra Vibe skill files must not be packaged")
    if not ((output/".vibe/manifest.json").read_bytes() == (ROOT/".vibe/manifest.json").read_bytes()):
        raise AssertionError("Vibe House contract check 19 failed")
    if not (sorted(p.name for p in (output/".vibe").iterdir()) == ["manifest.json"]):
        raise AssertionError("Vibe House contract check 20 failed")
    if not ((output/"bars/BUILD_RECEIPT.txt").read_text().find("vibe_house_skill=installed") >= 0):
        raise AssertionError("Vibe House contract check 21 failed")
    # Negative-path proof: a mutated manifest MUST fail the real runtime builder.
    import shutil
    bad_repo = base / "bad-contract-repo"
    (bad_repo / ".agents/skills/vibe-engineering").mkdir(parents=True)
    (bad_repo / ".vibe").mkdir(parents=True)
    (bad_repo / "bars").mkdir(parents=True)
    (bad_repo / "scripts").mkdir(parents=True)
    (bad_repo / ".agents/skills/bars-skill-router").mkdir(parents=True)
    (bad_repo / ".agents/skills/composio").mkdir(parents=True)
    (bad_repo / "bars/skills").mkdir(parents=True)
    shutil.copy2(ROOT / ".agents/skills/bars-skill-router/SKILL.md", bad_repo / ".agents/skills/bars-skill-router/SKILL.md")
    shutil.copy2(ROOT / ".agents/skills/composio/SKILL.md", bad_repo / ".agents/skills/composio/SKILL.md")
    shutil.copy2(ROOT / ".agents/skills/composio/SOURCE.json", bad_repo / ".agents/skills/composio/SOURCE.json")
    shutil.copy2(ROOT / "bars/skills/live-registry.json", bad_repo / "bars/skills/live-registry.json")
    shutil.copy2(ROOT / ".agents/skills/vibe-engineering/SKILL.md", bad_repo / ".agents/skills/vibe-engineering/SKILL.md")
    shutil.copy2(ROOT / "bars/hermes-overlay.json", bad_repo / "bars/hermes-overlay.json")
    shutil.copy2(ROOT / "scripts/build-bars-hermes-runtime.sh", bad_repo / "scripts/build-bars-hermes-runtime.sh")
    mutated = dict(manifest)
    mutated["sourceCommit"] = "0" * 40
    (bad_repo / ".vibe/manifest.json").write_text(json.dumps(mutated))
    subprocess.run(["git", "init", "-q", str(bad_repo)], check=True)
    bad = subprocess.run(
        ["bash", str(bad_repo/"scripts/build-bars-hermes-runtime.sh"), str(pauli), str(upstream), str(base/"bad-output")],
        cwd=bad_repo, capture_output=True, text=True, check=False,
    )
    if bad.returncode == 0 or "manifest sourceCommit diverged" not in bad.stderr:
        raise AssertionError(f"mutated Vibe House sourceCommit must fail closed (exit={bad.returncode}; stderr={bad.stderr[-900:]!r})")
    print("PASS: mutated manifest rejected by real runtime builder")
print("PASS: BARS actual Hermes overlay includes pinned Vibe law and manifest only")
