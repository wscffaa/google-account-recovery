# Contributing to google-account-recovery

Thank you for contributing to `google-account-recovery`. Keep every pull request focused, tested, and sanitized.

## Privacy and Safety Redlines

- Use RFC 2606 placeholder domains (`example.com`, `example.org`, `example.net`) and synthetic names in all examples, fixtures, and tests.
- Never submit personal names, real email addresses, phone numbers, credentials, cookies, private proxy node names, airport names, or real IP addresses.
- Keep passwords, Passkey registration, 2FA/SMS prompts, CAPTCHA challenges, and final appeal submissions strictly human-operated. Never add automation that bypasses anti-bot controls.

## Local Verification

Run the Python unit tests and secret scan before opening a pull request:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v
gitleaks detect --source "$PWD" --no-git --redact
```

If you edit documentation or visual assets, update the matching English and Chinese files together and verify rendered previews before submitting.

## Pull Request Guidelines

- Describe the motivation, concrete changes, and verification commands in your pull request description.
- Add or update unit tests in `tests/test_check_appeal_text.py` for every linter rule or CLI behavior change.
- Follow [CODE_OF_CONDUCT.md](https://github.com/wscffaa/google-account-recovery/blob/main/CODE_OF_CONDUCT.md) and report security vulnerabilities privately per [SECURITY.md](https://github.com/wscffaa/google-account-recovery/blob/main/SECURITY.md).
