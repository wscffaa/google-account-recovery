<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/hero-light.svg">
  <img alt="google-account-recovery" src=".github/assets/hero-light.svg" width="560">
</picture>

<p><strong>Review your own Google account appeal before you decide whether to submit it.</strong></p>

<p>
  <a href="https://github.com/wscffaa/google-account-recovery/actions/workflows/test-skill.yml?query=branch%3Amain"><img src="https://img.shields.io/github/actions/workflow/status/wscffaa/google-account-recovery/test-skill.yml?branch=main&amp;style=flat-square&amp;label=tests%20%28main%29" alt="Test Skill on main"></a>
  <a href="https://github.com/wscffaa/google-account-recovery/releases"><img src="https://img.shields.io/github/v/release/wscffaa/google-account-recovery?style=flat-square&amp;label=release" alt="Release"></a>
  <a href="https://www.skills.sh/"><img src="https://img.shields.io/badge/skills.sh-compatible-059669?style=flat-square" alt="skills.sh compatible"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2563EB?style=flat-square" alt="MIT License"></a>
</p>

<p><a href="#quick-start">Quick Start</a> · <a href="#copy-to-agent">Copy-to-Agent</a> · <a href="#local-review">Local review</a> · <a href="#live-linter-demo">Demo</a> · <a href="SAFETY.md">Safety</a></p>

</div>

# google-account-recovery

English | [中文](README.zh.md)

The [agent skill](skills/google-account-recovery/SKILL.md) includes a standalone Python 3 checker. It flags issues such as leftover placeholders and email addresses in a draft. You can run it offline without installing a plugin.

> [!IMPORTANT]
>
> Use this only for your own account. Handle passwords, passkeys, recovery codes, 2FA and CAPTCHA yourself. Only you may submit an appeal. A local check cannot predict Google's decision. Read [SAFETY.md](SAFETY.md) before sharing anything with an agent.

## Quick Start

### Option 1 — Run the checker locally

From a trusted checkout, pipe in a synthetic draft. The short sample intentionally produces `WARN` for length and exits with code `0`.

```sh
printf '%s' 'This is a fictional draft for a local check.' |
  python3 -I -S -B skills/google-account-recovery/scripts/check_appeal_text.py --file - --json
```

### Option 2 — Install as a cross-host Agent Skill (`skills.sh`)

```sh
npx skills add wscffaa/google-account-recovery
```

### Option 3 — Install in Claude Code (`.claude-plugin/`)

```sh
/plugin marketplace add wscffaa/google-account-recovery
/plugin install google-account-recovery@google-account-recovery
```

## Copy-to-Agent

Paste this into an agent already working in a trusted copy of the repository.

```text
Read SAFETY.md. Skip the full skill. Check only this synthetic text offline.
Do not install anything, use the network, open a browser, sign in,
attempt recovery, access personal data or credentials, change settings,
bypass checks or submit anything. If the local script is missing, stop.
Run only this command from the repository root.
printf '%s' 'This is a fictional draft for a local check.' |
  python3 -I -S -B skills/google-account-recovery/scripts/check_appeal_text.py --file - --json
Report only overall, charCount and the check that warned. Stop there.
```

## Local review

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/workflow-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/workflow-light.svg">
  <img alt="Your draft goes to the local text checker. You review the flags and decide whether to submit." src=".github/assets/workflow-light.svg" width="540">
</picture>
</div>

For a private check, run the script yourself with a redacted file outside the repository. Use `--file` for the draft and optionally `--compare` for an earlier version you wrote. Check every flag against the facts. Keep important details even if a word triggers a warning.

## Live Linter Demo

<div align="center">
  <img src=".github/assets/linter-demo.gif" alt="check_appeal_text.py terminal demo catching proxy words and template reuse, then passing a clean 812-char rewritten draft" width="820">
</div>

<details>
<summary>Example for a separate 812-character draft using <code>--compare</code> and <code>--json</code></summary>

```json
{
  "schemaVersion": 1,
  "overall": "PASS",
  "charCount": 812,
  "checks": [
    {
      "id": "length",
      "status": "PASS",
      "message": "Appeal length 812 is within recommended range (600-920, hard limit 1000)."
    },
    {
      "id": "network_proxy_vocab",
      "status": "PASS",
      "matched": [],
      "message": "No forbidden network or proxy vocabulary detected."
    },
    {
      "id": "coppa_age_risk",
      "status": "PASS",
      "matched": [],
      "message": "No COPPA age-risk wording detected."
    },
    {
      "id": "unreplaced_placeholder",
      "status": "PASS",
      "matched": [],
      "message": "No unreplaced template placeholders detected."
    },
    {
      "id": "embedded_email",
      "status": "PASS",
      "count": 0,
      "message": "No embedded email addresses detected in the appeal body."
    },
    {
      "id": "cross_appeal_similarity",
      "status": "PASS",
      "message": "All 1 compared prior appeal(s) are below similarity threshold 0.55."
    }
  ],
  "similarities": [
    {
      "file": "compare#1",
      "sequenceRatio": 0.2314,
      "trigramJaccard": 0.0412,
      "maxSimilarity": 0.2314,
      "threshold": 0.55,
      "status": "PASS"
    }
  ]
}
```

</details>

## FAQ & Safety Boundaries

<details>
<summary>What does a passing check tell me?</summary>

The draft passed the local text rules. The checker cannot verify account ownership, factual accuracy or eligibility. Review the original and any translation side by side. Verify the contact address privately and make your own decision.

</details>

<details>
<summary>What data appears in the report?</summary>

The report can include matched terms, character counts, email counts and comparison scores. Earlier drafts are identified by labels such as `compare#1`. Keep reports and shell history private. An agent host may retain inputs and outputs.

</details>

## Community, Security, and License

- [SAFETY.md](SAFETY.md) — Runtime boundaries and how to stop
- [SECURITY.md](SECURITY.md) — How to report a software vulnerability privately
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) — Community standards and conduct reporting
- [CONTRIBUTING.md](CONTRIBUTING.md) — Contribution guidelines and local verification
- [CHANGELOG.md](CHANGELOG.md) — Release history
- [LICENSE](LICENSE) — MIT License · [Third-party and asset notices](THIRD_PARTY_NOTICES.md)
