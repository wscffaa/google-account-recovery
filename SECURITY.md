# Security Policy

## Supported Versions

Only the latest `1.x` release on the `main` branch receives security fixes.

| Version | Supported |
|---|---|
| Latest `1.x` release on `main` | :white_check_mark: |
| Older `1.x` releases | :x: |
| `< 1.0` | :x: |

## Reporting a Vulnerability

Report security issues privately through GitHub Security Advisories at `https://github.com/wscffaa/google-account-recovery/security/advisories/new`. Do not open a public issue for credential-handling flaws, redaction leaks, or workflow bypasses.

Include the affected file path, reproduction steps, and expected versus observed behavior. Maintainers acknowledge reports within 72 hours and publish a fix before disclosure.

## Scope and Redlines

- `skills/google-account-recovery/scripts/check_appeal_text.py` is strictly read-only and must never echo raw email addresses or prior appeal text in stdout, stderr, or JSON output.
- Skill instructions must keep passwords, Passkey enrollment, 2FA/SMS verification, CAPTCHA challenges, and final appeal submission strictly human-operated.
- Never submit real email addresses, personal names, cookies, proxy node names, or real IP addresses in reports, issues, or pull requests.
