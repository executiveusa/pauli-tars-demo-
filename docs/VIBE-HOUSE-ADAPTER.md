# BARS Vibe House adapter — fail-closed local release path

Canonical Vibe Engineering version: 3.0.1, source commit `ea50f6b889fb67a8068a1289ad5af6de1a9b30b4`.

The upstream House requires two security audits of the exact release candidate. Its `scripts/security-audit-gate.mjs` and `factory/vendor/security-audit-skill/` are not present in BARS; never pretend they are.

## Reuse the existing BARS execution surfaces

- Security review procedure: `skills/library/security-sweep.md`.
- Security/adversarial behavioral test suite: `tests/run_all.sh`.
- Independent Vibe Code Review (OpenCodeReview).
- BARS Hermes production contract: `.github/workflows/bars-hermes-production-gate.yml`.
- BARS mandatory project review skill: `.agents/skills/vibe-project-review/SKILL.md`.

## Required local release sequence

1. Lock exact candidate SHA, the intended deployment target, rollback SHA, and owner approval requirements.
2. Independent security auditor #1 follows `skills/library/security-sweep.md` and runs the applicable existing BARS security/adversarial suite in an isolated test environment. Record candidate SHA, reviewer, timestamp, command, result, findings, dispositions, and evidence links.
3. Fresh independent security auditor #2 repeats the audit against the unchanged exact candidate and records a separate receipt. A builder cannot serve as either approval authority.
4. Verify the BARS CI suite, Hermes production contract, and OpenCodeReview for the same candidate. Require zero unresolved critical/high findings, and evidence-backed fixed or authorized dispositions for any medium-or-above findings.
5. An independent Judge returns only SHIP or HOLD. Without both audit receipts, evidence, rollback and required owner approval the verdict is HOLD. A successful merge or Vercel READY status is not a substitute.
6. After an authorized release, verify the exact live SHA and behavior before claiming PRODUCTION VERIFIED.

This is a BARS-specific procedural mapping, not a claim that the upstream validator has run. Do not silently waive the House security requirement. If the upstream validator is adopted later, migrate through its own reviewed PR.

**This PR activates governance routing only; it does not grant SHIP approval.**
