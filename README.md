<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/hero-light.svg">
  <img alt="google-account-recovery — Cross-Host Agent Skill" src=".github/assets/hero-light.svg" width="760">
</picture>

<p><strong>Risk-Downgrade &amp; Differentiated Appeal SOP for Google Accounts</strong></p>

<p>
  <a href="https://github.com/wscffaa/google-account-recovery/actions/workflows/test-skill.yml"><img src="https://img.shields.io/github/actions/workflow/status/wscffaa/google-account-recovery/test-skill.yml?style=flat-square&label=tests" alt="CI Tests"></a>
  <a href="https://github.com/wscffaa/google-account-recovery/releases"><img src="https://img.shields.io/github/v/release/wscffaa/google-account-recovery?style=flat-square&label=release" alt="Release"></a>
  <a href="https://skills.sh"><img src="https://img.shields.io/badge/skills.sh-compatible-059669?style=flat-square" alt="skills.sh compatible"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-2563EB?style=flat-square" alt="MIT License"></a>
</p>

<p><a href="#quick-start">Quick Start</a> · <a href="#live-linter-demo">Linter Demo</a> · <a href="#recovery--appeal-decision-workflow">Workflow</a> · <a href="#official-tools--pitfalls">Tools &amp; Pitfalls</a> · <a href="#faq--safety-boundaries">FAQ</a></p>

</div>

# google-account-recovery

English | [中文](README.zh.md)

`google-account-recovery` is a cross-host Agent Skill (`Claude Code`, `Codex`, `Antigravity`, `Cursor`, `OpenCode`) paired with a zero-dependency Python 3 read-only appeal linter (`check_appeal_text.py`) for structured Google account risk-downgrade recovery and differentiated disabled-account appeals.

> [!IMPORTANT]
>
> **Human-only security boundary & proxy isolation**: Passwords, Passkey registration, 2FA/SMS verification, recovery codes, **all CAPTCHA / "verify you are human" challenges**, and clicking the final "Submit appeal" button must be completed exclusively by the human user. Agents never solve or bypass CAPTCHAs, hand control back to the user for the final submission click after side-by-side EN/ZH and Step-3 contact email approval, and only inspect the confirmation receipt afterwards. When adjusting Clash Party routing, switch **only** the general Google web proxy group to a clean **Hong Kong (HK)** node (fallbacks: **TW** / **SG**; never **JP** or **US**) and never touch dedicated fail-closed AI/Claude proxy groups.

## Quick Start

### Option 1 — Install as a cross-host Agent Skill (`skills.sh`)

```sh
npx skills add wscffaa/google-account-recovery
```

### Option 2 — Install in Claude Code (`.claude-plugin/`)

```sh
/plugin marketplace add wscffaa/google-account-recovery
/plugin install google-account-recovery@google-account-recovery
```

### Option 3 — Run the read-only appeal linter locally

```sh
python3 skills/google-account-recovery/scripts/check_appeal_text.py --file draft.txt
python3 skills/google-account-recovery/scripts/check_appeal_text.py --file draft-2.txt --compare draft-1.txt --json
```

## Live Linter Demo

<div align="center">
  <img src=".github/assets/linter-demo.gif" alt="check_appeal_text.py terminal demo catching proxy words and template reuse, then passing a clean 812-char rewritten draft" width="820">
</div>

<details>
<summary>Sample <code>--json</code> output (<code>schemaVersion: 1</code>, sanitized)</summary>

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

## Recovery & Appeal Decision Workflow

<div align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/assets/workflow-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset=".github/assets/workflow-light.svg">
  <img alt="Recovery and Appeal Decision Workflow" src=".github/assets/workflow-light.svg" width="900">
</picture>
</div>

| Stage | Goal | Key Rules | Reference |
|---|---|---|---|
| 1. Proxy Isolation | Avoid unroutable US (`244444`/`96831`) and JP (`0005`/`00590104`) SMS shortcodes | Switch only general Google web group to HK (fallback TW/SG); keep dedicated AI/Claude proxy groups untouched | [proxy-isolation-and-cloud-shell.md](skills/google-account-recovery/references/proxy-isolation-and-cloud-shell.md) |
| 2. Incognito + Cloud Shell | Trigger risk-downgrade login in a clean browser context | Open fresh Incognito (`Cmd + Shift + N` / `Ctrl + Shift + N`) to `https://shell.cloud.google.com`; human completes login, 2FA, and CAPTCHA | [proxy-isolation-and-cloud-shell.md](skills/google-account-recovery/references/proxy-isolation-and-cloud-shell.md) |
| 3. Branch A (Active) / Branch B (Disabled) | Either harden active account or submit a differentiated appeal | Branch A: enroll Passkey + TOTP + 10 Backup Codes; Branch B: draft 750–900 char EN appeal, pass `check_appeal_text.py`, obtain human final approval | [differentiated-appeal-playbook.md](skills/google-account-recovery/references/differentiated-appeal-playbook.md) |
| 4. Post-Submit Cooling | Prevent queue resets and protect recoverable data | Restore everyday node, wait 12 hours to 2 business days without repeated retries, and use Google Takeout if a temporary session remains | [post-submit-and-pitfalls.md](skills/google-account-recovery/references/post-submit-and-pitfalls.md) |

## Official Tools & Pitfalls

| Tool / URL | Role in Workflow | Official Source / Command |
|---|---|---|
| Clash Party | General web proxy group selection (HK / TW / SG only) | `brew install --cask clash-party` · `https://github.com/mihomo-party-org/clash-party/releases` |
| Chromium / Ego Lite | Clean Incognito session (`Cmd + Shift + N` / `Ctrl + Shift + N`) | Standard browser Incognito mode |
| Google Cloud Shell | Risk-downgrade authentication entry point | `https://shell.cloud.google.com` |
| Google Account Security | Passkey, Authenticator (TOTP), and 10 offline Backup Codes | `https://myaccount.google.com/security` |
| Google Takeout | Data rescue export if a final appeal is rejected while a session works | `https://takeout.google.com` |

> [!WARNING]
>
> **Avoid virtual SMS rental platforms and defunct extensions**: Temporary SMS-receive numbers trigger immediate re-locks permanently tied to an inaccessible disposable number. Legacy helper extensions such as `google-qr-sms-helper` are unmaintained and introduce credential-exposure risks.

## FAQ & Safety Boundaries

<details>
<summary>Why must Japan (JP) and United States (US) nodes be avoided?</summary>

US nodes frequently trigger US domestic shortcodes (`244444` or `96831`) and Japan nodes trigger JP domestic shortcodes (`0005` or `00590104`), neither of which international SIM cards can reliably route. Hong Kong (HK), Taiwan (TW), and Singapore (SG) nodes avoid those domestic shortcode traps.

</details>

<details>
<summary>Does this skill ever automate passwords, 2FA, CAPTCHAs, or final appeal submission?</summary>

No. Passwords, Passkey registration, 2FA/SMS prompts, all CAPTCHA challenges, and clicking the final "Submit appeal" button are strictly human-only. The skill pauses at every authentication boundary, runs `check_appeal_text.py` locally, presents side-by-side EN/ZH text plus the Step-3 contact email for explicit user approval, and hands control back to the user to submit personally.

</details>

<details>
<summary>Why does <code>check_appeal_text.py</code> block phrases like <code>for my child</code> by default?</summary>

Using child-related wording on an adult Google account frequently triggers a secondary COPPA age-compliance rejection. Unless the account was genuinely created via Google Family Link (opt in with `--family-link`), state personal use or `family member` instead.

</details>

<details>
<summary>How does the linter protect privacy when scanning draft appeals?</summary>

`check_appeal_text.py` is 100% read-only and never echoes raw email addresses, file paths, or prior appeal text in stdout, stderr, or `--json` output. Similarity reports emit only opaque index labels (`compare#1`, `compare#2`, ...) and numeric scores.

</details>

## Community, Security, and License

- [SECURITY.md](SECURITY.md) — Private vulnerability reporting via GitHub Security Advisories
- [CHANGELOG.md](CHANGELOG.md) — Release history (`1.0.0`)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) — Community standards and conduct reporting
- [CONTRIBUTING.md](https://github.com/wscffaa/google-account-recovery/blob/main/CONTRIBUTING.md) — Contribution guidelines and local verification
- [LICENSE](LICENSE) — MIT License (`Copyright (c) 2026 wscffaa`)
