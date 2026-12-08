---
name: google-account-recovery
description: Guides operators through Google account risk-downgrade recovery (HK/TW/SG proxy isolation, Incognito + Cloud Shell, Passkey/TOTP hardening) and differentiated disabled-account appeals with strict human-only password, 2FA, CAPTCHA, and submission boundaries.
---

# Google Account Recovery Skill

Use this skill when an operator needs to recover a Google account trapped in an unusable US/JP SMS shortcode verification loop, downgrade risk via Cloud Shell, harden a recovered account, or draft and lint a differentiated appeal for a disabled Google account.

## Hard Security and Compliance Boundaries

- Human-only authentication and anti-bot boundary: Passwords, Passkey registration, 2FA/SMS/OTP verification, recovery codes, and **all CAPTCHA or "verify you are human" challenges** must be completed exclusively by the human user. Never solve, click through, automate, store, log, or bypass any authentication or CAPTCHA prompt.
- Explicit human final-submission gate: Before any appeal is submitted, run `scripts/check_appeal_text.py`, present the paragraph-by-paragraph English and Chinese appeal text plus the Step-3 contact email to the user, wait for explicit approval, and then hand control back to the user so the user personally clicks the final "Submit appeal" button. Only inspect the official confirmation receipt *after* the user finishes submitting.
- Proxy isolation contract: Only adjust the general Google web proxy group in Clash Party to a clean **Hong Kong (HK)** node (fallbacks: **Taiwan (TW)** or **Singapore (SG)**). Never modify dedicated fail-closed AI or Claude proxy groups, listeners, or host routing configs.
- Sanitization redline: Keep examples, logs, and reports free of personal names, real email addresses, private proxy node names, airport names, cookies, credentials, and real IP addresses.

## Progressive Workflow

Follow the stage that matches the user's current account state and read only the corresponding reference:

| Stage | When to read | Reference |
|---|---|---|
| 1. Proxy isolation & Cloud Shell risk-downgrade | Account is stuck in a US (`244444`/`96831`) or JP (`0005`/`00590104`) SMS loop, or needs a clean Incognito login path and post-recovery Passkey/TOTP hardening | [references/proxy-isolation-and-cloud-shell.md](references/proxy-isolation-and-cloud-shell.md) |
| 2. Differentiated disabled-account appeal | Google displays an account-disabled notice with a 3-step appeal flow (reason, appeal text `<= 1000` chars, contact email) | [references/differentiated-appeal-playbook.md](references/differentiated-appeal-playbook.md) |
| 3. Post-submission cooling period & pitfalls | Appeal has been submitted, or the user asks about virtual SMS platforms, legacy helper extensions, or Takeout data rescue | [references/post-submit-and-pitfalls.md](references/post-submit-and-pitfalls.md) |

## Local Appeal Linter

Before showing any draft appeal for final approval, validate it locally by invoking `scripts/check_appeal_text.py` resolved relative to this `SKILL.md` directory (`<skill-dir>`):

```sh
python3 <skill-dir>/scripts/check_appeal_text.py --file draft.txt
python3 <skill-dir>/scripts/check_appeal_text.py --file draft2.txt --compare draft1.txt --json
```

Use `--family-link` only when the account was genuinely created under Google Family Link; otherwise keep default COPPA safeguards enabled.
