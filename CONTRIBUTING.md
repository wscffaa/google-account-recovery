# Contributing to google-account-recovery

Thank you for contributing to `google-account-recovery`. Keep every pull request focused, tested, and sanitized.

## Privacy and Safety Redlines

- Use RFC 2606 placeholder domains (`example.com`, `example.org`, `example.net`) and synthetic names in all examples, fixtures, and tests.
- Never submit personal names, real email addresses, phone numbers, credentials, cookies, private proxy node names, airport names, or real IP addresses.
- Keep passwords, Passkey registration, 2FA/SMS prompts, CAPTCHA challenges, and final appeal submissions strictly human-operated. Never add automation that bypasses anti-bot controls.

## Choosing a channel

Use the bug or feature form for ordinary changes. Read [SAFETY.md](SAFETY.md) before testing. Keep vulnerability details private and follow [SECURITY.md](SECURITY.md). Use [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) to report harassment or other conduct concerns.

## Local verification

From the repository root, run the same Python discovery command as [Test Skill](.github/workflows/test-skill.yml) and scan the working files with a version of Gitleaks that supports `dir`.

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v
gitleaks dir --redact=100 .
git diff --check
```

Use synthetic input only. The release tests use a mock GitHub CLI. No live account or network access is needed for the unit tests.

- Update [English](README.md) and [Chinese](README.zh.md) together. Check language links, the main-branch test badge and both Copy-to-Agent examples.
- Preview the SVGs in both themes at narrow and full widths. Check the image fallback and alternative text. Keep scripts, embedded fonts and remote resources out of diagrams.
- Document asset sources, permission to redistribute and required attribution in [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md). Preserve the [MIT notice](LICENSE).

## Pull requests

Explain the change and give verification commands and results. Add regression coverage under `tests/` for any changed behavior. Keep private drafts and real account data out of fixtures, patches and logs.
